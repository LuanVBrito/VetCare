import os
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))

NOVA_TELA = """async function telaDashboard(conteudo) {
  // dashboard interativo: código em dashboard.js, carregado na primeira visita
  if (!window.montarDashboard) {
    await new Promise((ok, falha) => {
      const tag = el('script', { src: 'dashboard.js' });
      tag.onload = ok;
      tag.onerror = () => falha(new Error('Não foi possível carregar dashboard.js'));
      document.head.append(tag);
    });
  }
  return window.montarDashboard(conteudo);
}
"""

BLOCO_ROTAS = """

# Detalhes extras do dashboard interativo (gráficos)
from modulos.dashboard import graficos  # noqa: E402

graficos.registrar(bp)
"""


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()


def gravar(caminho, texto):
    with open(os.path.join(RAIZ, caminho), "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def main():
    for arquivo in ("frontend/dashboard.js", "modulos/dashboard/graficos.py"):
        if not os.path.exists(os.path.join(RAIZ, arquivo)):
            sys.exit(f"Falta o arquivo {arquivo}. Copie os arquivos do pacote para a pasta do projeto primeiro.")

    js = ler("frontend/app.js")
    if "window.montarDashboard" in js:
        print("app.js: já estava ligado.")
    else:
        novo, n = re.subn(r"async function telaDashboard\(conteudo\) \{.*?\n\}\n", lambda _: NOVA_TELA, js, count=1, flags=re.S)
        if n != 1:
            sys.exit("Não achei a função telaDashboard em frontend/app.js. Me mande o arquivo que eu ajusto.")
        gravar("frontend/app.js", novo)
        print("app.js: ligado.")

    rotas = ler("modulos/dashboard/rotas.py")
    if "graficos.registrar" in rotas:
        print("rotas.py: já estava ligado.")
    else:
        gravar("modulos/dashboard/rotas.py", rotas.rstrip("\n") + BLOCO_ROTAS)
        print("rotas.py: ligado.")
    print("Pronto. Reinicie o servidor (python app.py) e abra o Dashboard.")


if __name__ == "__main__":
    main()
