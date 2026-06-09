import tkinter as tk
from tkinter import filedialog, messagebox
import PyPDF2
import sqlite3
import os


def processar_projeto():

    # Janela para selecionar o PDF
    root = tk.Tk()
    root.withdraw()

    caminho_pdf = filedialog.askopenfilename(
        title="Selecione um arquivo PDF",
        filetypes=[("Arquivos PDF", "*.pdf")]
    )

    if not caminho_pdf:
        messagebox.showwarning(
            "Aviso",
            "Nenhum arquivo foi selecionado."
        )
        return

    try:
        # ==========================
        # LEITURA DO PDF
        # ==========================
        texto_completo = ""

        with open(caminho_pdf, "rb") as arquivo:
            leitor = PyPDF2.PdfReader(arquivo)

            for pagina in leitor.pages:
                texto = pagina.extract_text()

                if texto:
                    texto_completo += texto + "\n"

        # ==========================
        # CRIAR ARQUIVO TXT
        # ==========================
        caminho_txt = os.path.splitext(caminho_pdf)[0] + ".txt"

        with open(caminho_txt, "w", encoding="utf-8") as arquivo_txt:
            arquivo_txt.write(texto_completo)

        # ==========================
        # BANCO DE DADOS SQLITE
        # ==========================

        # Cria o banco na mesma pasta do arquivo Python
        caminho_banco = os.path.join(
            os.path.dirname(__file__),
            "dados_projeto.db"
        )

        print("\nBanco criado em:")
        print(caminho_banco)

        conexao = sqlite3.connect(caminho_banco)
        cursor = conexao.cursor()

        # Criar tabela
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_arquivo TEXT NOT NULL,
                conteudo TEXT NOT NULL
            )
        """)

        # Verificar tabelas existentes
        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type='table'
        """)

        tabelas = cursor.fetchall()

        print("\nTabelas encontradas:")
        print(tabelas)

        # Inserir conteúdo do PDF
        nome_pdf = os.path.basename(caminho_pdf)

        cursor.execute("""
            INSERT INTO documentos
            (nome_arquivo, conteudo)
            VALUES (?, ?)
        """, (nome_pdf, texto_completo))

        conexao.commit()

        # Mostrar registros salvos
        cursor.execute("SELECT * FROM documentos")

        registros = cursor.fetchall()

        print("\nRegistros encontrados:")
        for registro in registros:
            print(registro)

        # Contar registros
        cursor.execute("SELECT COUNT(*) FROM documentos")
        total_registros = cursor.fetchone()[0]

        conexao.close()

        # ==========================
        # MENSAGEM FINAL
        # ==========================
        messagebox.showinfo(
            "Sucesso",
            f"PDF convertido para TXT!\n\n"
            f"Banco salvo em:\n{caminho_banco}\n\n"
            f"Total de registros: {total_registros}"
        )

    except Exception as erro:
        messagebox.showerror(
            "Erro",
            f"Ocorreu um erro:\n\n{erro}"
        )


if __name__ == "__main__":
    processar_projeto()
