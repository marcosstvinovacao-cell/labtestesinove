#!/usr/bin/env python3
"""Bot focado em responder perguntas com base apenas em planilhas do Google Sheets autorizadas."""

from __future__ import annotations

import io
import os
import sys
from dataclasses import dataclass
from typing import Dict, List

import pandas as pd
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from openai import OpenAI

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]


@dataclass
class WorksheetData:
    spreadsheet_id: str
    spreadsheet_title: str
    worksheet_title: str
    dataframe: pd.DataFrame


class SheetsQABot:
    def __init__(self, service_account_file: str, allowed_spreadsheet_ids: List[str]) -> None:
        creds = Credentials.from_service_account_file(service_account_file, scopes=SCOPES)
        self.service = build("sheets", "v4", credentials=creds)
        self.allowed_ids = [s.strip() for s in allowed_spreadsheet_ids if s.strip()]

    def _get_spreadsheet_metadata(self, spreadsheet_id: str) -> dict:
        return (
            self.service.spreadsheets()
            .get(spreadsheetId=spreadsheet_id, includeGridData=False)
            .execute()
        )

    def _read_worksheet(self, spreadsheet_id: str, worksheet_title: str) -> pd.DataFrame:
        result = (
            self.service.spreadsheets()
            .values()
            .get(spreadsheetId=spreadsheet_id, range=worksheet_title)
            .execute()
        )
        values = result.get("values", [])
        if not values:
            return pd.DataFrame()

        headers = values[0]
        rows = values[1:] if len(values) > 1 else []

        width = len(headers)
        padded_rows = [row + [""] * (width - len(row)) for row in rows]
        return pd.DataFrame(padded_rows, columns=headers)

    def load_data(self) -> List[WorksheetData]:
        worksheets: List[WorksheetData] = []
        for spreadsheet_id in self.allowed_ids:
            metadata = self._get_spreadsheet_metadata(spreadsheet_id)
            spreadsheet_title = metadata.get("properties", {}).get("title", spreadsheet_id)
            for sheet in metadata.get("sheets", []):
                worksheet_title = sheet.get("properties", {}).get("title", "Aba")
                df = self._read_worksheet(spreadsheet_id, worksheet_title)
                worksheets.append(
                    WorksheetData(
                        spreadsheet_id=spreadsheet_id,
                        spreadsheet_title=spreadsheet_title,
                        worksheet_title=worksheet_title,
                        dataframe=df,
                    )
                )
        return worksheets


def dataframe_to_csv_preview(df: pd.DataFrame, max_rows: int = 150) -> str:
    if df.empty:
        return "(aba vazia)"
    cut = df.head(max_rows)
    stream = io.StringIO()
    cut.to_csv(stream, index=False)
    return stream.getvalue()


def build_prompt_context(worksheets: List[WorksheetData]) -> str:
    parts = []
    for ws in worksheets:
        preview = dataframe_to_csv_preview(ws.dataframe)
        parts.append(
            "\n".join(
                [
                    f"SPREADSHEET_ID: {ws.spreadsheet_id}",
                    f"SPREADSHEET_TITULO: {ws.spreadsheet_title}",
                    f"ABA: {ws.worksheet_title}",
                    "DADOS_CSV:",
                    preview,
                ]
            )
        )
    return "\n\n---\n\n".join(parts)


def answer_question(question: str, context: str, model: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return (
            "OPENAI_API_KEY não configurada. Defina a chave para respostas com IA "
            "ou conecte outro provedor compatível com a API OpenAI."
        )

    client = OpenAI(api_key=api_key)

    system_message = (
        "Você é um analista de dados de Google Sheets. "
        "Responda somente com base no conteúdo fornecido no contexto. "
        "Se a pergunta não puder ser respondida com os dados, diga claramente: "
        "'Não encontrei essa informação nas planilhas autorizadas.' "
        "Nunca invente valores. Cite as abas/fontes usadas na resposta."
    )

    user_message = (
        "Contexto de planilhas autorizadas:\n"
        f"{context}\n\n"
        f"Pergunta do usuário: {question}"
    )

    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ],
        temperature=0,
    )

    return response.output_text.strip()


def parse_allowed_sheet_ids() -> List[str]:
    raw = os.getenv("ALLOWED_SPREADSHEET_IDS", "").strip()
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def validate_env() -> Dict[str, str]:
    config = {
        "service_account_file": os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "").strip(),
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip(),
    }

    missing = [k for k, v in config.items() if not v and k == "service_account_file"]
    if missing:
        raise RuntimeError(
            "Configuração ausente: GOOGLE_SERVICE_ACCOUNT_FILE. "
            "Defina o caminho do JSON da service account."
        )
    return config


def main() -> int:
    try:
        config = validate_env()
    except RuntimeError as exc:
        print(f"Erro: {exc}")
        return 1

    allowed_ids = parse_allowed_sheet_ids()
    if not allowed_ids:
        print(
            "Erro: ALLOWED_SPREADSHEET_IDS vazio. Informe IDs de planilhas separados por vírgula."
        )
        return 1

    bot = SheetsQABot(config["service_account_file"], allowed_ids)
    worksheets = bot.load_data()
    context = build_prompt_context(worksheets)

    if not worksheets:
        print("Nenhuma aba encontrada nas planilhas autorizadas.")
        return 1

    print("Bot pronto. Pergunte sobre as planilhas autorizadas (digite 'sair' para encerrar).")
    while True:
        question = input("\nPergunta: ").strip()
        if question.lower() in {"sair", "exit", "quit"}:
            print("Encerrado.")
            return 0
        if not question:
            continue
        answer = answer_question(question=question, context=context, model=config["model"])
        print(f"\nResposta:\n{answer}")


if __name__ == "__main__":
    sys.exit(main())
