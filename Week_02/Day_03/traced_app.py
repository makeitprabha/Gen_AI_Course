from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()


def main() -> None:
    # 1. Prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Answer simply in 1-2 short lines."),
        ("human", "{question}"),
    ])

    # 2. Chat model
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    # 3. Output parser (extracts clean string output from AIMessage)
    output_parser = StrOutputParser()

    # Compose the chain: Prompt -> Model -> Output Parser
    chain = prompt | model | output_parser

    questions = [
        "What is an LLM in one simple sentence?",
        "What is RAG and why use it with an LLM?",
        "How does tracing help debug a bad RAG answer? Give a quick example.",
    ]

    for idx, question in enumerate(questions, start=1):
        answer = chain.invoke({"question": question})
        print(f"=== Prompt {idx} ===")
        print(question)
        print(f"\n--- Parsed Output {idx} ---")
        print(answer)
        print()


if __name__ == "__main__":
    main()