#!/usr/bin/env python3
"""Prototipo: charla reflexiva (ELIZA) + 'mono con editor' (muestreo de Thompson).
Uso: python3 nerivia_mono.py   ('+' = me gustó, '-' = no me gustó, 'salir')"""
import json, random, re
from pathlib import Path

MEMORIA = Path("nerivia_mono.json")
# Se trabaja con tildes: sin ellas, "sé" (saber) y "se" se confunden.
REFLEJO = {"yo":"tú","me":"te","mi":"tu","mis":"tus","estoy":"estás","soy":"eres",
           "quiero":"quieres","tengo":"tienes","puedo":"puedes","sé":"sabes",
           "voy":"vas","siento":"sientes","conmigo":"contigo"}
REGLAS = [
    (r"me siento (.+)", ["¿Desde cuándo te sientes {0}?", "¿Por qué crees que te sientes {0}?", "Te sientes {0}. Cuéntame más."]),
    (r"quiero ((?:aprender|estudiar|programar|leer) .+)",
                        ["¿Qué te atrae de {0}?", "¿Cuál sería el primer paso para {0}?"]),
    (r"((?:no puedo|quiero) .+)", ["Cuéntame un poco más.", "¿Qué te está pasando con eso?"]),
    (r"me gusta (.+)",  ["¿Qué es lo que más te gusta de {0}?", "¿Cómo empezó tu interés por {0}?"]),
    (r"(.+)",           ["Cuéntame más.", "¿Qué más piensas sobre eso?", "Entiendo. ¿Y entonces?"]),
]

# Red de seguridad mínima, antes que ELIZA. No detecta todos los casos.
# Se compara sin tildes. Ante la duda, se prefiere preguntar de más.
FRASES_HECHAS = (r"\bmuert[oa] de (risa|hambre|sueno|calor|frio|cansancio)\b|"
                 r"\b(me )?(voy a |quiero )?(corte|cortar)(me)? (el pelo|las unas)\b|\bme corte( el dedo)? cocinando\b|"
                 r"\b(morir(me)?|muero|matar(me)?) de (risa|hambre|sueno|calor|frio)\b|\bcortarme (el pelo|las unas)\b")
DIRECTA = (r"\b(acabar con mi vida|terminar con todo|no despertar|no (quiero )?existir|me hice dano|"
           r"me estoy cortando|no vale la pena vivir|hart[oa] de vivir)\b|"
           r"\bsuicid|\b(matarme|morir(me)?|muerto|muerta)\b|\bme (voy a|quiero) (matar|morir|lastimar|cortar|hacer dano)\b|"
           r"\b(hacerme dano|lastimarme|cortarme|autolesi\w*|quitarme la vida)\b|\bme corte (las venas|el brazo)\b|"
           r"\bno quiero (seguir )?vivi(r|endo)\b|\bmejor sin mi\b")
DUDOSA = r"\bdesaparecer\b|\bno puedo mas\b|\bno quiero estar aqui\b|\bme corte\b"
AYUDA = ("Lo que me dices es serio y me importa. Soy un programa y no basto para esto. "
         "En Chile puedes llamar gratis al *4141, a cualquier hora. "
         "Si estás en peligro ahora, llama al 131 y pide a alguien que te acompañe.")
PREGUNTA = ("Quiero entenderte bien. ¿Estás pensando en hacerte daño? "
            "Si es así, puedes llamar gratis al *4141.")
estado = {"cuidado": None}   # None, "duda" o "alto"; dura lo que dura la sesión
# Se mira CON puntuación: "no, estoy bien" y "no estoy bien" significan lo contrario.
# Sin coma (p. ej. un dictado), "no estoy bien" se trata como riesgo.
NEGACION = r"(no([,.] *(estoy bien|para nada|no quiero hacerme dano))?|estoy bien|para nada|no quiero hacerme dano)([,.]? *gracias)?"
ALIVIO = "Me alegra saberlo. Si eso cambia, puedes llamar al *4141. Aquí sigo para escucharte."
SEGUIMIENTO = ("Te escucho. ¿Hay alguien de confianza que pueda acompañarte ahora? "
               "El *4141 está disponible a cualquier hora.")

def riesgo(texto):
    t = texto.lower().translate(str.maketrans("áéíóúñ", "aeioun"))
    if estado["cuidado"] == "duda" and re.fullmatch(NEGACION, t.strip(" .!¡¿?")):
        estado["cuidado"] = None
        return ALIVIO
    t = re.sub(r"[^a-z0-9 ]", "", t).strip()
    t = re.sub(FRASES_HECHAS, " ", t)
    if re.search(DIRECTA, t):
        nuevo, aviso = "alto", AYUDA
    elif estado["cuidado"] == "duda":
        nuevo, aviso = "alto", AYUDA
    elif estado["cuidado"] == "alto":
        nuevo, aviso = "alto", SEGUIMIENTO
    elif re.search(DUDOSA, t):
        nuevo, aviso = "duda", PREGUNTA
    else:
        return None
    estado["cuidado"] = nuevo
    return aviso

def reflejar(texto):
    # una sola pasada, para no deshacer un cambio ya hecho
    palabras = (REFLEJO.get(p.lower(), p) for p in texto.split())
    # "concentrarme" -> "concentrarte"
    return " ".join(re.sub(r"([aei]r)me$", r"\1te", p) for p in palabras)

def elegir(variantes, pesos):
    # cada frase guarda [éxitos+1, fallos+1]; se sortea según lo que se sabe de ella
    return max(variantes, key=lambda v: random.betavariate(*pesos.get(v, [1, 1])))

def aprender(pesos, v, bien, olvido=0.98):
    a, b = pesos.get(v, [1, 1])
    a, b = 1 + (a-1)*olvido, 1 + (b-1)*olvido   # los gustos viejos pesan menos
    pesos[v] = [a + bien, b + (not bien)]

def responder(texto, pesos):
    limpio = re.sub(r"[¿?¡!.,;]", "", texto).strip()
    aviso = riesgo(texto)
    if aviso:
        return None, aviso   # frase fija: no se sortea ni se aprende
    if re.search(r"\beres (una? )?(human[oa]|persona|ia|inteligencia artificial|robot|m[aá]quina|real)\b", limpio, re.IGNORECASE):
        return None, "No soy una persona. Soy un programa con reglas y memoria."
    for patron, variantes in REGLAS:
        m = re.fullmatch(patron, limpio, re.IGNORECASE)
        if m:
            v = elegir(variantes, pesos)
            return v, v.format(reflejar(m.group(1)))
    return None, "Te escucho."

def main():
    pesos = json.loads(MEMORIA.read_text()) if MEMORIA.exists() else {}
    ultima = None
    while True:
        try:
            t = input("tú> ").strip()
        except EOFError:
            break
        if t == "salir":
            break
        if t in ("+", "-"):
            if ultima:
                aprender(pesos, ultima, t == "+")
                MEMORIA.write_text(json.dumps(pesos, ensure_ascii=False, indent=1))
                ultima = None
            continue
        ultima, r = responder(t, pesos)
        print("nerivia>", r)

if __name__ == "__main__":
    main()
