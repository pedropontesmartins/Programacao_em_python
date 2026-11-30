import io
import os
import platform
import subprocess
import tempfile
import imageio_ffmpeg
import translators as ts
from gtts import gTTS
from gtts.lang import tts_langs

os.system("")

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
RED = "\033[91m"
WHITE = "\033[97m"

OUTPUT_FILE = "speech_completo.mp3"

POPULAR_LANGS = [
    ("pt", "Português"),
    ("en", "Inglês"),
    ("es", "Espanhol"),
    ("fr", "Francês"),
    ("ja", "Japonês"),
    ("de", "Alemão"),
    ("it", "Italiano"),
    ("ko", "Coreano"),
    ("zh-CN", "Chinês (Simp.)"),
    ("ru", "Russo"),
    ("ar", "Árabe"),
    ("hi", "Hindi"),
]


def copy_to_clipboard(text: str) -> bool:
    system = platform.system().lower()
    try:
        if system == "windows":
            subprocess.run(["clip"], input=text.encode("utf-16le"), check=True)
            return True
        if system == "darwin":
            subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
            return True
        for cmd in (["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
            try:
                subprocess.run(cmd, input=text.encode("utf-8"), check=True)
                return True
            except FileNotFoundError:
                continue
    except Exception:
        pass
    return False


def append_tts_to_file(translated_text: str, lang: str, output_file: str = OUTPUT_FILE) -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    mp3_buffer = io.BytesIO()
    tts = gTTS(text=translated_text, lang=lang)
    tts.write_to_fp(mp3_buffer)
    mp3_bytes = mp3_buffer.getvalue()

    with tempfile.TemporaryDirectory() as tmpdir:
        novo_path = os.path.join(tmpdir, "novo.mp3")
        with open(novo_path, "wb") as f:
            f.write(mp3_bytes)

        if not os.path.exists(output_file):
            with open(output_file, "wb") as f:
                f.write(mp3_bytes)
            return

        existente_copia = os.path.join(tmpdir, "existente.mp3")
        with open(output_file, "rb") as src, open(existente_copia, "wb") as dst:
            dst.write(src.read())

        silencio_path = os.path.join(tmpdir, "silencio.mp3")
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-f",
                "lavfi",
                "-i",
                "anullsrc=r=24000:cl=mono",
                "-t",
                "0.4",
                "-q:a",
                "4",
                silencio_path,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

        lista_path = os.path.join(tmpdir, "lista.txt")
        with open(lista_path, "w", encoding="utf-8") as lf:
            lf.write(f"file '{existente_copia.replace(chr(92), '/')}'\n")
            lf.write(f"file '{silencio_path.replace(chr(92), '/')}'\n")
            lf.write(f"file '{novo_path.replace(chr(92), '/')}'\n")

        temp_saida = os.path.join(tmpdir, "combinado.mp3")
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                lista_path,
                "-c",
                "copy",
                temp_saida,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

        with open(temp_saida, "rb") as src, open(output_file, "wb") as dst:
            dst.write(src.read())


def print_banner() -> None:
    print(f"\n{CYAN}{BOLD}╔══════════════════════════════════════════════════════╗{RESET}")
    print(f"{CYAN}{BOLD}║{WHITE}      PYTHON TEXT-TO-SPEECH & TRADUTOR DE ÁUDIO       {CYAN}{BOLD}║{RESET}")
    print(f"{CYAN}{BOLD}║{DIM}{WHITE}        Digite {RED}{BOLD}0{RESET}{DIM}{WHITE} a qualquer momento para encerrar        {CYAN}{BOLD}║{RESET}")
    print(f"{CYAN}{BOLD}╚══════════════════════════════════════════════════════╝{RESET}\n")


def print_menu() -> None:
    print(f"\n{BLUE}{BOLD}┌────────────────── IDIOMAS POPULARES ─────────────────┐{RESET}")
    for i in range(0, len(POPULAR_LANGS), 2):
        c1, n1 = POPULAR_LANGS[i]
        left = f"{YELLOW}{BOLD}[{c1:<5}]{RESET} {WHITE}{n1:<17}{RESET}"
        if i + 1 < len(POPULAR_LANGS):
            c2, n2 = POPULAR_LANGS[i + 1]
            right = f"{YELLOW}{BOLD}[{c2:<5}]{RESET} {WHITE}{n2:<17}{RESET}"
            print(f"{BLUE}{BOLD}│{RESET}  {left} {BLUE}│{RESET} {right} {BLUE}{BOLD}│{RESET}")
        else:
            empty_right = " " * 24
            print(f"{BLUE}{BOLD}│{RESET}  {left} {BLUE}│{RESET} {empty_right} {BLUE}{BOLD}│{RESET}")
    print(f"{BLUE}{BOLD}├──────────────────────────────────────────────────────┤{RESET}")
    print(f"{BLUE}{BOLD}│{RESET}  {MAGENTA}{BOLD}[buscar]{RESET} Pesquisar    {CYAN}{BOLD}[todos]{RESET} Ver todos    {RED}{BOLD}[0]{RESET} Sair  {BLUE}{BOLD}│{RESET}")
    print(f"{BLUE}{BOLD}└──────────────────────────────────────────────────────┘{RESET}")


def choose_language(available_langs: dict[str, str]) -> str | None:
    print_menu()

    while True:
        choice = input(f"{GREEN}{BOLD}▸{RESET} Escolha o idioma {DIM}[Enter = en]{RESET}: ").strip()

        if choice == "0":
            return None

        if not choice:
            return "en"

        lower = choice.lower()

        if lower == "todos":
            print(f"\n{CYAN}{BOLD}--- Todos os idiomas suportados ---{RESET}")
            for code, name in sorted(available_langs.items()):
                print(f"  {YELLOW}{code:<8}{RESET} {DIM}→{RESET} {WHITE}{name}{RESET}")
            print()
            continue

        if lower == "buscar":
            term = input(f"{MAGENTA}{BOLD}🔎 Termo (nome em inglês ou código, 0 volta):{RESET} ").strip().lower()
            if term == "0":
                continue
            matches = {
                code: name
                for code, name in available_langs.items()
                if term in name.lower() or term in code.lower()
            }
            if matches:
                print(f"\n{GREEN}{BOLD}--- Resultados da busca ---{RESET}")
                for code, name in sorted(matches.items()):
                    print(f"  {YELLOW}{code:<8}{RESET} {DIM}→{RESET} {WHITE}{name}{RESET}")
                print()
            else:
                print(f"{RED}✖ Nenhum idioma encontrado com '{term}'.{RESET}\n")
            continue

        matched_code = next((c for c in available_langs if c.lower() == lower), None)
        if matched_code:
            return matched_code

        print(f"{RED}✖ Código '{choice}' inválido. Use um código da lista, 'buscar' ou '0'.{RESET}")


def translate_text(text: str, target_lang: str) -> str:
    providers = ["bing", "alibaba", "yandex", "baidu"]
    for provider in providers:
        try:
            result = ts.translate_text(text, translator=provider, to_language=target_lang)
            if result and result.strip():
                return result
        except Exception:
            continue
    raise RuntimeError("Não foi possível traduzir o texto no momento.")


def main() -> None:
    available_langs = tts_langs()
    print_banner()

    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)

    historico_textos: list[str] = []

    while True:
        text = input(f"{GREEN}{BOLD}▸{RESET} Digite o texto para falar {DIM}(ou 0 para sair){RESET}: ").strip()

        if text == "0":
            if historico_textos:
                copiado = copy_to_clipboard("\n".join(historico_textos))
                status_clip = (
                    f"{GREEN}copiados para a área de transferência!{RESET}"
                    if copiado
                    else f"{YELLOW}não foi possível copiar automaticamente.{RESET}"
                )
                print(f"\n{CYAN}{BOLD}Resumo:{RESET} áudio final salvo em {WHITE}{os.path.abspath(OUTPUT_FILE)}{RESET}")
                print(f"{CYAN}{BOLD}Textos:{RESET} {status_clip}")
            print(f"\n{CYAN}{BOLD}Programa encerrado. Até a próxima! 👋{RESET}\n")
            break

        if not text:
            print(f"{YELLOW}⚠ Nenhum texto digitado. Tente novamente ou digite 0 para sair.{RESET}\n")
            continue

        lang = choose_language(available_langs)
        if lang is None:
            print(f"\n{CYAN}{BOLD}Programa encerrado. Até a próxima! 👋{RESET}\n")
            break

        try:
            print(f"{DIM}Traduzindo e anexando ao áudio único...{RESET}")
            translated_text = translate_text(text, lang)
            append_tts_to_file(translated_text, lang, OUTPUT_FILE)
            historico_textos.append(translated_text)

            copiado = copy_to_clipboard(translated_text)
            clip_msg = f"{GREEN}Sim (Ctrl+V pronto){RESET}" if copiado else f"{YELLOW}Não disponível neste ambiente{RESET}"

            print(f"\n{GREEN}{BOLD}✔ Sucesso!{RESET}")
            print(f"  {BOLD}Idioma:{RESET}  {YELLOW}{lang}{RESET}")
            print(f"  {BOLD}Texto:{RESET}   {WHITE}{translated_text}{RESET}")
            print(f"  {BOLD}Copiado:{RESET} {clip_msg}")
            print(
                f"  {BOLD}Áudio:{RESET}   {CYAN}{OUTPUT_FILE}{RESET} "
                f"{DIM}(acumulado com {len(historico_textos)} trecho(s)){RESET}\n"
            )
        except Exception as e:
            print(f"\n{RED}{BOLD}✖ Erro ao processar:{RESET} {e}\n")


if __name__ == "__main__":
    main()