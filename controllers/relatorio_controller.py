"""Controller: geração de relatórios em Excel e PDF."""

from pathlib import Path
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from fpdf import FPDF

from controllers.producao_controller import producao_total_por_espeto
from controllers.funcionario_controller import ranking_funcionarios
from controllers.estoque_controller import estoque_espetos, listar_materias_primas
from controllers.pedido_controller import pedidos_do_dia
from controllers.perda_controller import perdas_do_dia
from utils.helpers import hoje, formatar_data_br

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
EXCEL_DIR = REPORTS_DIR / "excel"
PDF_DIR = REPORTS_DIR / "pdf"
EXCEL_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)

COR_CABECALHO = "C2410C"  # tom "ember" usado também na interface


def _nome_arquivo(prefixo: str, extensao: str, data_inicio: str, data_fim: str) -> str:
    if data_inicio == data_fim:
        sufixo = data_inicio
    else:
        sufixo = f"{data_inicio}_a_{data_fim}"
    carimbo = datetime.now().strftime("%H%M%S")
    return f"{prefixo}_{sufixo}_{carimbo}.{extensao}"


def gerar_relatorio_excel(data_inicio=None, data_fim=None) -> str:
    """Gera um .xlsx com produção, ranking, pedidos, perdas e estoque.
    Retorna o caminho completo do arquivo gerado."""
    data_inicio = data_inicio or hoje()
    data_fim = data_fim or data_inicio

    wb = Workbook()
    fonte_titulo = Font(bold=True, color="FFFFFF", size=12)
    preenchimento = PatternFill(start_color=COR_CABECALHO, end_color=COR_CABECALHO, fill_type="solid")

    def estilizar_cabecalho(ws, colunas):
        for col_idx, titulo in enumerate(colunas, start=1):
            celula = ws.cell(row=1, column=col_idx, value=titulo)
            celula.font = fonte_titulo
            celula.fill = preenchimento
            celula.alignment = Alignment(horizontal="center")
        ws.freeze_panes = "A2"

    # --- Aba: Produção total por espeto ---
    ws1 = wb.active
    ws1.title = "Produção por Espeto"
    estilizar_cabecalho(ws1, ["Espeto", "Quantidade Produzida"])
    for item in producao_total_por_espeto(data_inicio, data_fim):
        ws1.append([item["espeto"], item["total"]])
    ws1.column_dimensions["A"].width = 30

    # --- Aba: Ranking de funcionários ---
    ws2 = wb.create_sheet("Ranking Funcionários")
    estilizar_cabecalho(ws2, ["Funcionário", "Total Produzido"])
    for item in ranking_funcionarios(data_inicio, data_fim):
        ws2.append([item["funcionario"], item["total"]])
    ws2.column_dimensions["A"].width = 28

    # --- Aba: Estoque de espetos (sobras) ---
    ws3 = wb.create_sheet("Estoque de Espetos")
    estilizar_cabecalho(ws3, ["Espeto", "Produzido", "Pedido", "Perdido", "Sobra/Estoque"])
    for item in estoque_espetos(data_fim):
        ws3.append([item["nome"], item["produzido"], item["pedido"], item["perdido"], item["sobra"]])
    ws3.column_dimensions["A"].width = 30

    # --- Aba: Estoque de matéria-prima ---
    ws4 = wb.create_sheet("Estoque Matéria-Prima")
    estilizar_cabecalho(ws4, ["Matéria-Prima", "Unidade", "Estoque Atual", "Estoque Mínimo"])
    for item in listar_materias_primas():
        ws4.append([item["nome"], item["unidade"], item["estoque_atual"], item["estoque_minimo"]])
    ws4.column_dimensions["A"].width = 25

    # --- Aba: Pedidos do dia (data final do período) ---
    ws5 = wb.create_sheet("Pedidos")
    estilizar_cabecalho(ws5, ["Espeto", "Quantidade", "Cliente", "Registrado por", "Horário"])
    for item in pedidos_do_dia(data_fim):
        ws5.append([item["espeto"], item["quantidade"], item["cliente"] or "-",
                    item["registrado_por"] or "-", item["registrado_em"]])
    ws5.column_dimensions["A"].width = 28

    # --- Aba: Perdas do dia ---
    ws6 = wb.create_sheet("Perdas")
    estilizar_cabecalho(ws6, ["Item", "Quantidade", "Motivo", "Registrado por", "Horário"])
    for item in perdas_do_dia(data_fim):
        nome_item = item["espeto"] or item["materia_prima"]
        ws6.append([nome_item, item["quantidade"], item["motivo"] or "-",
                    item["registrado_por"] or "-", item["registrado_em"]])
    ws6.column_dimensions["A"].width = 28

    caminho = EXCEL_DIR / _nome_arquivo("relatorio", "xlsx", data_inicio, data_fim)
    wb.save(caminho)
    return str(caminho)


def gerar_relatorio_pdf(data_inicio=None, data_fim=None) -> str:
    """Gera um PDF-resumo (produção, ranking e estoque). Retorna o caminho."""
    data_inicio = data_inicio or hoje()
    data_fim = data_fim or data_inicio

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Relatorio - Controle de Espetinhos", ln=True)
    pdf.set_font("Helvetica", "", 11)
    periodo = formatar_data_br(data_inicio) if data_inicio == data_fim else \
        f"{formatar_data_br(data_inicio)} a {formatar_data_br(data_fim)}"
    pdf.cell(0, 8, f"Periodo: {periodo}", ln=True)
    pdf.ln(4)

    def secao(titulo, colunas, linhas, larguras):
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, titulo, ln=True)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(194, 65, 12)  # ember
        pdf.set_text_color(255, 255, 255)
        for col, w in zip(colunas, larguras):
            pdf.cell(w, 7, col, border=1, fill=True)
        pdf.ln()
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(0, 0, 0)
        for linha in linhas:
            for valor, w in zip(linha, larguras):
                pdf.cell(w, 7, str(valor), border=1)
            pdf.ln()
        pdf.ln(6)

    producao = producao_total_por_espeto(data_inicio, data_fim)
    secao("Producao por Espeto", ["Espeto", "Quantidade"],
          [[p["espeto"], p["total"]] for p in producao], [120, 40])

    ranking = ranking_funcionarios(data_inicio, data_fim)
    secao("Ranking de Funcionarios", ["Funcionario", "Total"],
          [[r["funcionario"], r["total"]] for r in ranking], [120, 40])

    estoque = estoque_espetos(data_fim)
    secao("Estoque de Espetos (sobra)", ["Espeto", "Produzido", "Pedido", "Perdido", "Sobra"],
          [[e["nome"], e["produzido"], e["pedido"], e["perdido"], e["sobra"]] for e in estoque],
          [70, 30, 30, 30, 30])

    caminho = PDF_DIR / _nome_arquivo("relatorio", "pdf", data_inicio, data_fim)
    pdf.output(str(caminho))
    return str(caminho)