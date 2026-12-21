#!/usr/bin/env python3
"""Atualiza eventos.json buscando eventos futuros no corredor Brasília ⇄ Luziânia.

Fontes públicas: páginas de busca do Sympla (JSON embutido na página).
Nunca inventa contato: o contato é a página do evento no Sympla
(botão "Falar com o organizador"). Se a busca falhar, mantém o
eventos.json atual (não apaga nada).
"""
import json, os, re, sys, unicodedata, urllib.request, urllib.parse
from datetime import date, timedelta, datetime, timezone
try:
    from zoneinfo import ZoneInfo
    FUSO = ZoneInfo('America/Sao_Paulo')
except Exception:
    FUSO = timezone(timedelta(hours=-3))

TERMOS = ["brasilia", "luziania", "valparaiso de goias", "reveillon brasilia",
          "cidade ocidental", "novo gama", "gama df", "ceilandia", "taguatinga",
          "samambaia", "guara df", "aguas claras df", "sobradinho df", "planaltina df"]
CIDADES_OK = ["brasilia", "luziania", "valparaiso", "cidade ocidental", "novo gama",
              "gama", "ceilandia", "taguatinga", "samambaia", "guara", "aguas claras",
              "sobradinho", "planaltina", "recanto das emas", "riacho fundo",
              "santa maria", "sao sebastiao", "paranoa", "itapoa", "vicente pires",
              "jardim inga", "jardim do inga", "santo antonio do descoberto"]
LIXO = ["curso", "palestra", "workshop", "congresso", "massagem", "terapia",
        "treinamento", "imersao", "mentoria", "online", "webinar", "city tour"]

def norm(s):
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()

LIVRE_KW = ["feira", "praca", "parque da cidade", "esplanada", "orla",
            "museu nacional", "torre digital", "palacio da alvorada",
            "micareta", "bloco de rua", "corrida", "caminhada", "feirinha"]

def classificar(e):
    """livre = rua/feira/lugar público (vender no entorno, sem pedir ao
    organizador); autorizacao = local fechado/organizador. Na dúvida,
    autorizacao — nunca promete que pode vender sem pedir."""
    if e.get("acesso") in ("livre", "autorizacao"):
        return e["acesso"]
    texto = norm(" ".join(str(e.get(k, "")) for k in ("nome", "local", "tipo", "publico")))
    return "livre" if any(k in texto for k in LIVRE_KW) else "autorizacao"

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")[:60] or "evento"

def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (EventosPipoca; busca de eventos publicos)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")

def coletar_json(obj, achados):
    """Anda recursivamente no JSON embutido procurando objetos de evento."""
    if isinstance(obj, dict):
        nome = obj.get("name") or obj.get("title") or obj.get("nome")
        ini = obj.get("start_date") or obj.get("startDate") or obj.get("date") or obj.get("start")
        if nome and ini and re.search(r"\d{4}-\d{2}-\d{2}", str(ini)):
            achados.append(obj)
        for v in obj.values():
            coletar_json(v, achados)
    elif isinstance(obj, list):
        for v in obj:
            coletar_json(v, achados)

def extrair_da_pagina(html):
    achados = []
    for m in re.finditer(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try: coletar_json(json.loads(m.group(1)), achados)
        except Exception: pass
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if m:
        try: coletar_json(json.loads(m.group(1)), achados)
        except Exception: pass
    return achados

def normalizar(o):
    nome = str(o.get("name") or o.get("title") or o.get("nome") or "").strip()
    ini = str(o.get("start_date") or o.get("startDate") or o.get("date") or o.get("start") or "")
    fim = str(o.get("end_date") or o.get("endDate") or o.get("end") or ini)
    d_ini = (re.search(r"\d{4}-\d{2}-\d{2}", ini) or [None])[0] if re.search(r"\d{4}-\d{2}-\d{2}", ini) else None
    m_fim = re.search(r"\d{4}-\d{2}-\d{2}", fim)
    if not nome or not d_ini:
        return None
    loc = o.get("location") or o.get("venue") or o.get("local") or {}
    if isinstance(loc, dict):
        addr = loc.get("address") or {}
        if isinstance(addr, dict):
            cidade = addr.get("addressLocality") or ""
            rua = addr.get("streetAddress") or ""
        else:
            cidade, rua = "", str(addr)
        local_nome = loc.get("name") or ""
        cidade = cidade or loc.get("city") or ""
    else:
        local_nome, cidade, rua = str(loc), "", ""
    local = ", ".join(x for x in [local_nome, rua, cidade] if x).strip(", ")
    url = o.get("url") or o.get("link") or ""
    if url and not str(url).startswith("http"):
        url = "https://www.sympla.com.br" + str(url)
    hora_m = re.search(r"T(\d{2}):(\d{2})", ini)
    hora = f"{hora_m.group(1)}h{hora_m.group(2) if hora_m.group(2)!='00' else ''}" if hora_m else "Conferir na fonte"
    evento = {"id": "auto-" + slug(nome) + "-" + d_ini, "nome": nome, "data": d_ini,
            "fim": m_fim.group(0) if m_fim else d_ini, "hora": hora,
            "cidade": cidade or "Brasília / entorno", "tipo": "Evento",
            "local": local or (cidade + " — conferir endereço na fonte"),
            "publico": "Achado na busca automática — conferir na fonte",
            "org": "Organização via Sympla", "contato": url,
            "contatoLabel": "Sympla — falar com organizador", "fonte": url}
    # Telefone/WhatsApp só se o organizador publicou na descrição
    desc = " ".join(str(o.get(k) or "") for k in ("description", "descricao", "detail", "details"))
    desc = re.sub(r"<[^>]+>", " ", desc)
    m_tel = re.search(r"(?:whats(?:app)?|telefone|infos?|contato|reservas?)[^0-9]{0,20}(\(\d{2}\)\s?9?\d{4}[-\s]?\d{4}|\d{2}\s9\d{4}[-\s]?\d{4})", desc, re.I)
    if m_tel:
        evento["telefone"] = m_tel.group(1).strip()
        evento["whatsapp"] = True
    evento["acesso"] = classificar(evento)
    return evento

def main():
    hoje = datetime.now(FUSO).date()  # dia de Brasilia, nao UTC
    limite = hoje + timedelta(days=75)
    try:
        atual = json.load(open("eventos.json", encoding="utf-8"))
        existentes = {e["id"]: e for e in atual.get("eventos", [])}
    except Exception:
        existentes = {}
    novos = 0
    for termo in TERMOS:
        url = "https://www.sympla.com.br/eventos?s=" + urllib.parse.quote(termo)
        try:
            html = baixar(url)
        except Exception as e:
            print("falha", termo, e); continue
        for bruto in extrair_da_pagina(html):
            e = normalizar(bruto)
            if not e or not e["contato"]:
                continue
            try:
                d = date.fromisoformat(e["data"]); f = date.fromisoformat(e["fim"])
            except Exception:
                continue
            if f < hoje or d > limite:
                continue
            texto = norm(e["nome"] + " " + e["cidade"] + " " + e["local"])
            if not any(c in texto for c in CIDADES_OK):
                continue
            if any(x in norm(e["nome"]) for x in LIXO):
                continue
            if e["id"] not in existentes:
                novos += 1
            antigo = existentes.get(e["id"]) or {}
            for campo in ("telefone", "whatsapp"):
                if campo in antigo and campo not in e:
                    e[campo] = antigo[campo]
            existentes[e["id"]] = e
    for e in existentes.values():
        e["acesso"] = classificar(e)
    eventos = [e for e in existentes.values()
               if e.get("fim", e["data"]) >= hoje.isoformat()]
    eventos.sort(key=lambda e: e["data"])
    saida = {"atualizadoEm": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
             "fonte": "Pesquisa automática (Sympla e agendas públicas) — contato só o publicado pelo organizador",
             "eventos": eventos}
    # escrita atomica: se cair no meio, o eventos.json atual fica intacto
    with open("eventos.json.tmp", "w", encoding="utf-8") as fh:
        json.dump(saida, fh, ensure_ascii=False)
    os.replace("eventos.json.tmp", "eventos.json")
    print(f"OK: {len(eventos)} eventos ({novos} novos)")

if __name__ == "__main__":
    main()
