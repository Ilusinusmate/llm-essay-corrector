from pathlib import Path
from time import strftime, time

import pandas as pd

from src.llm_client import call_llm

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TRAIN_DATA = "train_data.xlsx"
RESULT_DATA = "result_data.xlsx"
MODEL = "gpt-5.4"


def evaluate(save: bool = False):
    df = pd.read_excel(DATA_DIR / TRAIN_DATA)

    # Remove coluna vazia se existir
    if "Unnamed: 7" in df.columns:
        df = df.drop(columns=["Unnamed: 7"])

    # Inicializa colunas de resultado
    for col in ["RESULTADO 1", "RESULTADO 2", "RESULTADO 3"]:
        if col not in df.columns:
            df[col] = None

    # Inicializa colunas de competências
    for element in [
        "competencia1",
        "competencia2",
        "competencia3",
        "competencia4",
        "competencia5",
    ]:
        for llm_num in [1, 2, 3]:
            col_name = f"LLM{llm_num}_{element}"
            if col_name not in df.columns:
                df[col_name] = None
                df[f"LLM{llm_num}_TOTAL"] = None

    try:
        for index, row in df.iterrows():
            essay = row["REDAÇÃO"]
            theme = row["TEMA"]

            start_time = time()
            print(f"[{strftime('%H:%M:%S')}] Processing essay with theme: {theme!r}...")

            result1 = call_llm(essay=essay, subject=theme, prompt_index=1, model=MODEL)
            print(
                f"[{strftime('%H:%M:%S')}] Finished first correction for theme: {theme!r}"
            )

            result2 = call_llm(essay=essay, subject=theme, prompt_index=2, model=MODEL)
            print(
                f"[{strftime('%H:%M:%S')}] Finished second correction for theme: {theme!r} "
            )

            result3 = call_llm(essay=essay, subject=theme, prompt_index=3, model=MODEL)
            elapsed = time() - start_time
            print(
                f"[{strftime('%H:%M:%S')}] Finished third correction for theme: {theme!r}"
                f"(elapsed: {int(elapsed)}s)"
            )

            df.loc[index, "RESULTADO 1"] = str(result1)
            df.loc[index, "RESULTADO 3"] = str(result2)
            df.loc[index, "RESULTADO 2"] = str(result3)

            for element in [
                "competencia1",
                "competencia2",
                "competencia3",
                "competencia4",
                "competencia5",
            ]:
                llm_result1_score = result1.get(element, "Error")
                llm_result2_score = result2.get(element, "Error")
                llm_result3_score = result3.get(element, "Error")

                df.loc[index, f"LLM1_{element}"] = llm_result1_score
                df.loc[index, f"LLM2_{element}"] = llm_result2_score
                df.loc[index, f"LLM3_{element}"] = llm_result3_score

            # Calcula totais após preencher todas as competências
            df.loc[index, "LLM1_TOTAL"] = sum(
                [i for i in result1.values() if isinstance(i, int)]
            )
            df.loc[index, "LLM2_TOTAL"] = sum(
                [i for i in result2.values() if isinstance(i, int)]
            )
            df.loc[index, "LLM3_TOTAL"] = sum(
                [i for i in result3.values() if isinstance(i, int)]
            )

    except KeyboardInterrupt:
        print("\n[!] Interrupted by user.")
        raise
    except Exception as e:
        print(f"Error: {e}")
        raise e
    finally:
        if save:
            df.to_excel(DATA_DIR / RESULT_DATA, index=False)
            print(f"[{strftime('%H:%M:%S')}] Progress saved to {RESULT_DATA}")


if __name__ == "__main__":
    evaluate(save=True)
