import argparse
import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

PROMPT = (
    "Give me exactly 5 healthy breakfast ideas. "
    "Format strictly as a numbered list from 1 to 5, one idea per line, "
    "with no intro, no outro, and no preamble."
)


def get_llm(temperature: float = 0.7, seed: int | None = None) -> ChatOpenAI:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Export it in your environment before running."
        )

    kwargs = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": temperature,
    }
    if seed is not None:
        kwargs["model_kwargs"] = {"seed": seed}

    return ChatOpenAI(**kwargs)


def extract_text(message) -> str:
    content = message.content
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(parts).strip()
    return str(content).strip()


def run_once(temperature: float = 0.7, seed: int | None = None, debug_raw: bool = False) -> str:
    llm = get_llm(temperature=temperature, seed=seed)
    raw_message = llm.invoke(PROMPT)

    if debug_raw:
        print("--- RAW AIMESSAGE ---")
        print(raw_message)
        print("--- END RAW AIMESSAGE ---")

    return extract_text(raw_message)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 5 healthy breakfast ideas via LangChain.")
    parser.add_argument("--runs", type=int, default=1, help="Number of times to run the prompt.")
    parser.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature.")
    parser.add_argument("--seed", type=int, default=None, help="Optional seed for repeatability.")
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Print the full AIMessage object on the first run before fixing output.",
    )
    args = parser.parse_args()

    results: list[str] = []
    for i in range(args.runs):
        text = run_once(
            temperature=args.temperature,
            seed=args.seed,
            debug_raw=(args.raw and i == 0),
        )
        results.append(text)
        if args.runs > 1:
            print(f"=== Run {i + 1} ===")
        print(text)
        if args.runs > 1 and i < args.runs - 1:
            print()

    if args.runs >= 2:
        same = all(r == results[0] for r in results[1:])
        print(f"\nIdentical across all {args.runs} runs: {same}")


if __name__ == "__main__":
    main()