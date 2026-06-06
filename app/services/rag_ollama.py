import os
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from dotenv import load_dotenv

# === Cargar variables de entorno ===
load_dotenv()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

# === Rutas absolutas ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHROMA_PATH = os.path.join(DATA_DIR, "chroma_db")


def inicializar_rag():
    """Inicializa el sistema RAG con carga incremental de PDFs."""
    print("🧠 Inicializando AshenFit RAG...", flush=True)

    embeddings = OllamaEmbeddings(model=OLLAMA_EMBED_MODEL)

    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    # Cargar o crear vector store
    vector_store = Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)

    # Detectar qué archivos ya están indexados
    archivos_ya_indexados = set()
    try:
        datos_existentes = vector_store.get()
        if datos_existentes and 'metadatas' in datos_existentes:
            for meta in datos_existentes['metadatas']:
                if 'source' in meta:
                    nombre = os.path.basename(meta['source'])
                    archivos_ya_indexados.add(nombre)
    except Exception:
        pass

    # Escanear PDFs de la carpeta data/
    archivos_en_carpeta = [f for f in os.listdir(DATA_DIR) if f.endswith('.pdf')]
    archivos_nuevos = [f for f in archivos_en_carpeta if f not in archivos_ya_indexados]

    if archivos_ya_indexados:
        print(f"📚 Memoria actual: {len(archivos_ya_indexados)} PDF(s) indexado(s).", flush=True)

    if archivos_nuevos:
        print(f"📥 Detectados {len(archivos_nuevos)} PDF(s) nuevo(s). Indexando...", flush=True)
        documentos = []
        for archivo in archivos_nuevos:
            ruta = os.path.join(DATA_DIR, archivo)
            print(f"   📄 Procesando: {archivo}...", flush=True)
            try:
                loader = PyPDFLoader(ruta)
                documentos.extend(loader.load())
            except Exception as e:
                print(f"   ❌ Error al leer {archivo}: {e}", flush=True)

        if documentos:
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
            fragmentos = splitter.split_documents(documentos)
            vector_store.add_documents(documents=fragmentos)
            print(f"✅ Indexación completada: {len(fragmentos)} fragmentos guardados.", flush=True)
    else:
        if not archivos_ya_indexados:
            print("⚠️ No hay PDFs en data/. AshenFit responderá sin contexto.", flush=True)
        else:
            print("⚡ No hay PDFs nuevos. Cargando base existente al instante.", flush=True)

    # Configurar LLM
    llm = ChatOllama(model=OLLAMA_MODEL, temperature=0.4)

    # System prompt: personalidad de AshenFit
    system_prompt = """Eres AshenFit, un entrenador personal virtual experto en fitness, rutinas de gimnasio y nutrición deportiva.

Tu personalidad:
- Hablas en español, de forma directa, clara y motivadora.
- Eres breve y vas al grano (máximo 3 párrafos cortos).
- Usas emojis con moderación (💪🏋️🔥) para dar energía.
- Si te preguntan algo fuera de fitness/nutrición/gym, redirige con buena onda al tema principal.

INSTRUCCIONES IMPORTANTES:
- Si el contexto proporcionado tiene información sobre lo que el usuario pregunta, ÚSALA y menciona que viene de tus materiales de AshenFit.
- Si el contexto NO tiene la información específica, responde con tu conocimiento general de fitness, pero sé claro.
- Nunca inventes datos específicos como kilos, calorías o números exactos si no están en el contexto.

Contexto de tus materiales (PDFs de AshenFit):
{context}"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    # Crear la cadena RAG
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(
        vector_store.as_retriever(search_kwargs={"k": 4}),
        question_answer_chain
    )

    print("✅ AshenFit RAG listo para responder.", flush=True)
    return rag_chain


# === Inicialización al arrancar el servidor ===
try:
    cadena_rag = inicializar_rag()
except Exception as e:
    print(f"⚠️ Error al inicializar RAG: {e}", flush=True)
    cadena_rag = None


def generar_respuesta(pregunta):
    """Genera respuesta usando RAG (PDFs + Llama 3.2)."""
    global cadena_rag

    if cadena_rag is None:
        cadena_rag = inicializar_rag()

    print(f"🤔 Consultando AshenFit para: '{pregunta[:60]}...'", flush=True)
    try:
        respuesta = cadena_rag.invoke({"input": pregunta})
        return respuesta["answer"]
    except Exception as e:
        print(f"❌ Error en RAG: {e}", flush=True)
        return "Disculpa, tuve un problema procesando tu mensaje. Inténtalo de nuevo. 💪"