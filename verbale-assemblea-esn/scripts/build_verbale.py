#!/usr/bin/env python3
"""Genera il verbale .docx da un JSON (vedi references/formato-json.md).

Uso:
    python build_verbale.py verbale.json --config ../config/sezione.yaml --out ./output

Richiede: python-docx, pyyaml.
Stampa gli avvisi (votazioni che non tornano, punti da verificare) e il percorso del file creato.
Codice di uscita 0 anche con avvisi; 1 se il JSON non è valido.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys

try:
    import yaml
    from docx import Document
    from docx.enum.text import WD_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt
except ImportError as e:
    print(f"ERRORE: manca una libreria ({e.name}). Installa con: pip install python-docx pyyaml",
          file=sys.stderr)
    sys.exit(1)

MESI = ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio", "Agosto",
        "Settembre", "Ottobre", "Novembre", "Dicembre"]
MARKER_RE = re.compile(r"(\[(?:VERIFICARE|DATO SENSIBILE OMESSO)[^\]]*\])")
TOKEN_RE = re.compile(r"(\*\*.+?\*\*|==.+?==|\[(?:VERIFICARE|DATO SENSIBILE OMESSO)[^\]]*\])")
AVVISO_AUDIO = ("BOZZA RICAVATA SOLO DALLA REGISTRAZIONE AUDIO. Date, orari, presenti, deleghe e numeri "
                "delle votazioni evidenziati in giallo sono stati ricostruiti dall'audio e vanno verificati. "
                "Togliere questo avviso prima dell'invio ai soci.")

avvisi: list[str] = []
SOLO_AUDIO = False


def hl(v) -> str:
    """In modalità solo registrazione evidenzia un dato formale (se non è già un marcatore)."""
    v = str(v)
    if SOLO_AUDIO and v and not MARKER_RE.search(v) and "==" not in v:
        return f"=={v}=="
    return v


# ---------- utilità di formato ----------

def roman(n: int) -> str:
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
            (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


def parse_date(s: str):
    try:
        return dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def data_lunga(s: str) -> str:
    d = parse_date(s)
    return f"{d.day} {MESI[d.month - 1]} {d.year}" if d else str(s)


def data_breve(s: str) -> str:
    d = parse_date(s)
    return d.strftime("%d/%m/%Y") if d else str(s)


def persona(p: dict) -> str:
    nome = p.get("nome", "[VERIFICARE]")
    return f"{nome} - {p['ruolo']}" if p.get("ruolo") else nome


# ---------- costruzione del documento ----------

class Builder:
    def __init__(self, doc: Document):
        self.doc = doc
        self.bullet_num = self._new_numbering("bullet")

    # numerazione propria, così gli elenchi funzionano anche su carte intestate senza stili di elenco
    def _new_numbering(self, kind: str) -> int:
        numbering = self.doc.part.numbering_part.element
        abs_ids = [int(a.get(qn("w:abstractNumId"))) for a in numbering.findall(qn("w:abstractNum"))]
        num_ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
        abs_id = max(abs_ids + [0]) + 1
        num_id = max(num_ids + [0]) + 1
        a = OxmlElement("w:abstractNum")
        a.set(qn("w:abstractNumId"), str(abs_id))
        lvl = OxmlElement("w:lvl")
        lvl.set(qn("w:ilvl"), "0")
        for tag, val in [("w:start", "1"),
                         ("w:numFmt", "bullet" if kind == "bullet" else "decimal"),
                         ("w:lvlText", "•" if kind == "bullet" else "%1."),
                         ("w:lvlJc", "left")]:
            el = OxmlElement(tag)
            el.set(qn("w:val"), val)
            lvl.append(el)
        ppr = OxmlElement("w:pPr")
        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), "720")
        ind.set(qn("w:hanging"), "360")
        ppr.append(ind)
        lvl.append(ppr)
        a.append(lvl)
        # gli abstractNum devono precedere i num
        first_num = numbering.find(qn("w:num"))
        if first_num is not None:
            first_num.addprevious(a)
        else:
            numbering.append(a)
        n = OxmlElement("w:num")
        n.set(qn("w:numId"), str(num_id))
        ref = OxmlElement("w:abstractNumId")
        ref.set(qn("w:val"), str(abs_id))
        n.append(ref)
        numbering.append(n)
        return num_id

    def _apply_num(self, par, num_id: int):
        ppr = par._p.get_or_add_pPr()
        numpr = OxmlElement("w:numPr")
        ilvl = OxmlElement("w:ilvl")
        ilvl.set(qn("w:val"), "0")
        nid = OxmlElement("w:numId")
        nid.set(qn("w:val"), str(num_id))
        numpr.append(ilvl)
        numpr.append(nid)
        ppr.append(numpr)

    def runs(self, par, text: str, bold=False, italic=False):
        """Aggiunge testo con **grassetto** e marcatori evidenziati in giallo."""
        for tok in TOKEN_RE.split(str(text)):
            if not tok:
                continue
            if tok.startswith("**") and tok.endswith("**"):
                inner = tok[2:-2]
                if MARKER_RE.search(inner) or "==" in inner:
                    self.runs(par, inner, bold=True, italic=italic)  # marcatori dentro il grassetto
                    continue
                r = par.add_run(inner)
                r.bold = True
            elif tok.startswith("==") and tok.endswith("==") and len(tok) > 4:
                r = par.add_run(tok[2:-2])
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
                if bold:
                    r.bold = True
            elif MARKER_RE.fullmatch(tok):
                r = par.add_run(tok)
                r.bold = True
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
                avvisi.append(f"Da verificare: {tok}")
            else:
                r = par.add_run(tok)
                if bold:
                    r.bold = True
            if italic:
                r.italic = True
        return par

    def heading(self, text: str, level: int):
        par = self.doc.add_paragraph(style=f"Heading {level}")
        self.runs(par, text)
        par.paragraph_format.keep_with_next = True
        return par

    def para(self, text: str = "", bold=False, italic=False, keep_next=False, after=None):
        par = self.doc.add_paragraph()
        self.runs(par, text, bold=bold, italic=italic)
        if keep_next:
            par.paragraph_format.keep_with_next = True
        if after is not None:
            par.paragraph_format.space_after = Pt(after)
        return par

    def bullets(self, items):
        items = list(items)
        for i, it in enumerate(items):
            par = self.doc.add_paragraph()
            self.runs(par, it)
            self._apply_num(par, self.bullet_num)
            par.paragraph_format.space_after = Pt(2 if i < len(items) - 1 else 8)

    def numbered(self, items):
        num_id = self._new_numbering("decimal")
        items = list(items)
        for i, it in enumerate(items):
            par = self.doc.add_paragraph()
            self.runs(par, it)
            self._apply_num(par, num_id)
            par.paragraph_format.space_after = Pt(2 if i < len(items) - 1 else 8)


# ---------- testi standard ----------

def riga_presente(p: dict) -> str:
    return hl(_riga_presente(p)) if not MARKER_RE.search(_riga_presente(p)) else _riga_presente(p)


def _riga_presente(p: dict) -> str:
    s = p.get("nome", "[VERIFICARE]")
    if p.get("ruolo"):
        s += f" ({p['ruolo']})"
    if p.get("entra"):
        s += f" entra alle {p['entra']}"
    if p.get("esce"):
        s += f" esce alle {p['esce']}"
    if p.get("delega_di"):
        s += f" con delega di {p['delega_di']}"
    if p.get("note"):
        s += f" {p['note']}"
    return s


def frase_voti(n, singolare, plurale, zero):
    if n == 0:
        return zero
    if n == 1:
        return singolare
    return f"{n} {plurale}"


def votazione(b: Builder, v: dict, ctx: str):
    mod = v.get("modalita", "palese")
    if mod == "segreta":
        magg = v.get("maggioranza", "semplice")
        b.para(f"Viene effettuata una votazione segreta a maggioranza {magg}.", after=4)
    else:
        b.para("Viene proposta una votazione immediata e palese per alzata di mano.", after=4)

    pres = v.get("voti_presenti", "[VERIFICARE]")
    b.para(f"Al momento della votazione risultano presenti {hl(pres)} voti.", after=4)
    if v.get("quesito"):
        b.para(f"Il quesito votato è “{v['quesito']}”.")

    fav, con, ast = (v.get(k, "[VERIFICARE]") for k in ("favorevoli", "contrari", "astenuti"))
    par = b.para("Esito della votazione:", keep_next=True, after=2)
    for etichetta, val, last in (("Favorevoli", fav, False), ("Contrari", con, False), ("Astenuti", ast, True)):
        p = b.para(f"{etichetta}: {hl(val)}", after=8 if last else 2)
        p.paragraph_format.left_indent = Pt(18)
        if not last:
            p.paragraph_format.keep_with_next = True

    nums = [x for x in (fav, con, ast, pres)]
    if all(isinstance(x, int) for x in nums):
        if fav + con + ast != pres:
            avvisi.append(f"{ctx}: favorevoli + contrari + astenuti = {fav + con + ast}, "
                          f"ma i voti presenti sono {pres}.")
        parti = [frase_voti(fav, "un voto favorevole", "voti favorevoli", "nessun voto favorevole"),
                 frase_voti(con, "un voto contrario", "voti contrari", "nessun voto contrario"),
                 frase_voti(ast, "un'astensione", "astensioni", "nessuna astensione")]
        intro = f"Con {parti[0]}, {parti[1]} e {parti[2]}"
    else:
        intro = f"Con {fav} voti favorevoli, {con} voti contrari e {ast} astensioni"
    esito = v.get("esito", "[VERIFICARE: esito]")
    b.para(f"{intro}, {esito}.")


# ---------- documento ----------

def prepara_documento(cfg: dict, base_dir: str) -> Document:
    path = (cfg.get("carta_intestata") or "").strip()
    if path:
        full = path if os.path.isabs(path) else os.path.join(base_dir, path)
        if not os.path.isfile(full):
            avvisi.append(f"Carta intestata non trovata ({full}): uso un documento semplice.")
            doc = Document()
        else:
            doc = Document(full)
            body = doc.element.body
            for child in list(body):
                if child.tag != qn("w:sectPr"):
                    body.remove(child)
    else:
        doc = Document()

    styles = doc.styles
    if cfg.get("font"):
        styles["Normal"].font.name = cfg["font"]
    for name, size in (("Heading 1", 16), ("Heading 2", 13)):
        try:
            st = styles[name]
        except KeyError:
            continue
        st.font.size = Pt(size)
        st.font.bold = True
        st.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 12)
        st.paragraph_format.space_after = Pt(6)
    return doc


def costruisci(data: dict, cfg: dict, base_dir: str) -> Document:
    sez = cfg.get("sezione", {})
    nome_esteso = sez.get("nome_esteso", "[VERIFICARE: nome associazione]")
    nome_breve = sez.get("nome", nome_esteso)
    global SOLO_AUDIO
    SOLO_AUDIO = bool(data.get("solo_registrazione"))
    doc = prepara_documento(cfg, base_dir)
    b = Builder(doc)
    if SOLO_AUDIO:
        b.para(f"=={AVVISO_AUDIO}==", bold=True)
        avvisi.append("Modalità solo registrazione: verificare i dati evidenziati e togliere l'avviso in testa.")

    tipo = data.get("tipo", "ordinaria").lower()
    Tipo = tipo.capitalize()
    numero = data.get("numero")
    num_txt = roman(numero) if isinstance(numero, int) else str(numero or "[VERIFICARE]")

    b.heading(f"Verbale Assemblea {Tipo} n°{num_txt} del {data_breve(data.get('data'))}", 1)
    b.heading(nome_esteso, 1)

    b.para(f"L’assemblea Generale {Tipo} dell’associazione {nome_esteso} è convocata presso "
           f"**{hl(data.get('luogo', '[VERIFICARE: luogo]'))}**:", after=4)
    pc, sc = data.get("prima_convocazione", {}), data.get("seconda_convocazione", {})
    conv = [f"in **prima convocazione** il giorno {hl(data_lunga(pc.get('data')))} alle {hl(pc.get('ora', '[VERIFICARE]'))}"]
    if sc:
        conv.append(f"in **seconda convocazione** il giorno {hl(data_lunga(sc.get('data')))} alle {hl(sc.get('ora', '[VERIFICARE]'))}")
    b.bullets(conv)

    pres, verb = data.get("presidente", {}), data.get("verbalizzante", {})
    if pres.get("nome") and pres.get("nome") == verb.get("nome"):
        b.para(f"Presiede e Verbalizza **{persona(verb)}**")
    else:
        b.para(f"Presiede **{persona(pres)}** e Verbalizza **{persona(verb)}**")

    if data.get("aperta_in", "seconda") == "seconda":
        b.para(f"In data {hl(data_lunga(pc.get('data')))} alle ore {hl(pc.get('ora', '[VERIFICARE]'))} "
               f"**{persona(verb)}** constata l’**assenza del numero legale necessario** "
               f"per la valida costituzione dell’assemblea.", after=4)
        b.para("DICHIARA", bold=True, after=4)
        d1, d2 = parse_date(pc.get("data")), parse_date(sc.get("data"))
        if d1 and d2 and (d2 - d1).days == 1 and pc.get("ora") == sc.get("ora"):
            rinvio = "al giorno successivo, medesima ora e luogo"
        else:
            rinvio = f"al giorno {data_lunga(sc.get('data'))} alle ore {sc.get('ora', '[VERIFICARE]')}"
        b.para(f"Non aperta la seduta e la rinvia in seconda convocazione {rinvio}.", after=4)
        b.para(f"In data {hl(data_lunga(sc.get('data')))} **{persona(verb)}** dichiara aperta l’Assemblea "
               f"in seconda convocazione alle ore {hl(data.get('ora_apertura', '[VERIFICARE]'))} "
               f"essendo **regolarmente costituita**.")
    else:
        b.para(f"In data {hl(data_lunga(pc.get('data')))} **{persona(verb)}** dichiara aperta l’Assemblea "
               f"in prima convocazione alle ore {hl(data.get('ora_apertura', '[VERIFICARE]'))} "
               f"essendo **regolarmente costituita**.")

    etichette = cfg.get("categorie_presenti", {})
    for chiave, persone in (data.get("presenti") or {}).items():
        if not persone:
            continue
        b.heading(etichette.get(chiave, chiave.replace("_", " ").capitalize() + ":"), 2)
        b.bullets(riga_presente(p) for p in persone)
    if SOLO_AUDIO:
        b.para("[VERIFICARE: elenco dei presenti ricostruito dalla registrazione, completare con presenti effettivi, ruoli e deleghe]")

    odg = data.get("odg", [])
    b.heading("Ordine del Giorno:", 2)
    b.numbered(odg)

    b.heading(f"Si inizia alle {hl(data.get('ora_apertura', '[VERIFICARE]'))}", 2)
    b.heading("Svolgimento:", 2)
    for testo in data.get("apertura", []):
        b.para(testo)

    punti = data.get("punti", [])
    if len(punti) != len(odg):
        avvisi.append(f"L'ODG ha {len(odg)} punti ma lo svolgimento ne ha {len(punti)}.")
    for i, punto in enumerate(punti, 1):
        titolo = punto.get("titolo", f"[VERIFICARE: titolo punto {i}]")
        b.para(f"{i}. {titolo}", bold=True, keep_next=True, after=4)
        blocchi = punto.get("blocchi", [])
        if not blocchi:
            avvisi.append(f"Punto {i} ({titolo}) senza contenuto.")
        for blk in blocchi:
            t = blk.get("tipo", "paragrafo")
            if t == "paragrafo":
                b.para(blk.get("testo", ""))
            elif t == "elenco":
                b.bullets(blk.get("voci", []))
            elif t == "votazione":
                votazione(b, blk, f"Punto {i} ({titolo})")
            else:
                avvisi.append(f"Punto {i}: tipo di blocco sconosciuto '{t}', ignorato.")

    b.heading(f"L’assemblea si chiude alle {hl(data.get('ora_chiusura', '[VERIFICARE]'))}", 2)

    for firma in cfg.get("firme", []):
        chiave = firma.get("chi", "")
        chi = data.get(chiave, {})
        if chiave == "presidente" and data.get("presidente_associazione"):
            chi = data["presidente_associazione"]  # chi firma come Presidente, se diverso da chi presiede
        ruolo = firma.get("ruolo", "")
        if firma.get("chi") == "verbalizzante" and chi.get("ruolo") and chi.get("ruolo") != ruolo:
            ruolo = chi["ruolo"]  # verbalizza qualcuno che non è il Segretario
        b.para(f"{ruolo} {nome_breve}", italic=True, after=0, keep_next=True)
        b.para(chi.get("nome", "[VERIFICARE]"), italic=True, after=0, keep_next=True)
        b.para("Firma", italic=True, after=0, keep_next=True)
        b.para("_________________________", italic=True, after=18)

    return doc


def nome_file(data: dict, cfg: dict) -> str:
    d = parse_date(data.get("data"))
    sigle = cfg.get("sigle_tipo", {"ordinaria": "O", "straordinaria": "S"})
    sigla = sigle.get(data.get("tipo", "ordinaria").lower(), "X")
    num = data.get("numero", "")
    prefisso = d.strftime("%y.%m.%d") if d else "AA.MM.GG"
    return f"{prefisso}-{sigla}{num}.docx"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("--config", default=os.path.join(os.path.dirname(__file__), "..", "config", "sezione.yaml"))
    ap.add_argument("--out", default=".", help="cartella di output")
    args = ap.parse_args()

    try:
        with open(args.json, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERRORE: JSON non leggibile: {e}", file=sys.stderr)
        return 1
    with open(args.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    skill_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(args.config)), ".."))
    doc = costruisci(data, cfg, skill_dir)
    os.makedirs(args.out, exist_ok=True)
    out = os.path.join(args.out, nome_file(data, cfg))
    doc.save(out)

    if avvisi:
        print("AVVISI:")
        for a in dict.fromkeys(avvisi):
            print(f"  - {a}")
    print(f"Creato: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
