import discord
from discord.ext import commands
from discord.ext import tasks
import datetime
from datetime import datetime
import asyncio
import random

TOKEN = "TOKEN"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"{bot.user} está conectado.")
    print("Bot_estudio está listo para ayudarte!")

    if not revisar_tareas.is_running():
        revisar_tareas.start()


@bot.command()
async def start(ctx):
    mensaje = (
        "¡Hola! ¿Preparado para aprovechar mejor tu tiempo de estudio?\n\n"

        "Para tu estudio puedo hacer lo siguiente:\n"
        "• Guardar y recordarte tus tareas y exámenes con !tarea\n"
        "• Ayudarte en el estudio de tus exámenes con el comando !estudio\n"
        "• Crear un cronograma de estudio según tu situación con !cronograma\n"
        "• Contar el tiempo de tu estudio segun tu cronograma con !iniciar\n"
        "• Darte tips de estudio y descanso con `!tips`\n"
        "• Llevar un seguimiento de las metas definidas por ti con !metas\n\n"
        "• Darte tips de salud mental y motivaciones con !ayuda\n"
    )
    await ctx.send(mensaje)

tareas = []
recordatorios_enviados = []


@bot.command()
async def tarea(ctx):
    await ctx.send("¿Como se llama tu tarea/examen?")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    # Nombre
    nombre_msg = await bot.wait_for("message", check=check)
    nombre = nombre_msg.content

    # Dificultad
    await ctx.send("Que dificultad le de 1 a 5?")
    dificultad_msg = await bot.wait_for("message", check=check)
    dificultad = dificultad_msg.content

    # Prioridad
    await ctx.send("Que prioridad le pondrias entre baja, media y alta?")
    prioridad_msg = await bot.wait_for("message", check=check)
    prioridad = prioridad_msg.content.lower()

    # Fecha
    await ctx.send("Cuando se tiene que presentar/enviar? (DD/MM/AAAA)")
    fecha_msg = await bot.wait_for("message", check=check)
    fecha = fecha_msg.content

    # Días antes del recordatorio
    await ctx.send(
        "¿Cuántos días antes quieres que te recuerde?"
    )
    recuerdo_msg = await bot.wait_for("message", check=check)
    dias_recordatorio = int(recuerdo_msg.content)

    nueva_tarea = {
        "usuario": ctx.author,
        "nombre": nombre,
        "dificultad": dificultad,
        "prioridad": prioridad,
        "fecha": fecha,
        "dias_recordatorio": dias_recordatorio
    }

    tareas.append(nueva_tarea)

    await ctx.send(
        f"¡Tarea registrada!\n\n"
        f"Nombre: {nombre}\n"
        f"Dificultad: {dificultad}/5\n"
        f"Prioridad: {prioridad.capitalize()}\n"
        f"Fecha: {fecha}\n"
        f"Recordatorio: {dias_recordatorio} día antes"
    )


@tasks.loop(minutes=1440)
async def revisar_tareas():
    hoy = datetime.now().date()

    for tarea in tareas:
        fecha_entrega = datetime.strptime(
        tarea["fecha"],
        "%d/%m/%Y"
     ).date()
        dias_restantes = (fecha_entrega - hoy).days
        identificador = (
            tarea["usuario"].id,
            tarea["nombre"]
        )

        if (
            dias_restantes == tarea["dias_recordatorio"]
            and identificador not in recordatorios_enviados
        ):
            await tarea["usuario"].send(
                f"Recordatorio:\n"
                f"La tarea **{tarea['nombre']}** "
                f"vence en {dias_restantes} día(s).\n"
                f"Prioridad: {tarea['prioridad'].capitalize()}"
            )

            recordatorios_enviados.append(identificador)


@bot.command()
async def estudio(ctx):
    await ctx.send("De que materia quieres estudiar?")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    respuesta = await bot.wait_for("message", check=check)
    materia = respuesta.content.lower()

    if materia in ["matematicas", "matemáticas", "algebra", "álgebra", "calculo", "cálculo"]:
        mensaje = (
            "Recomendaciones de sitios matematicos:\n"
            "• Khan Academy\n"
            "• Math is Fun\n"
            "• Paul's Online Math Notes\n"
            "• Practicar ejercicios diariamente."
        )

    elif materia in ["historia"]:
        mensaje = (
            "Recomendaciones de sitios con informacion de la historia\n"
            "• Crash Course History\n"
            "• BBC History\n"
            "• Documentales educativos\n"
            "• Hacer líneas de tiempo y mapas conceptuales."
        )

    elif materia in ["biologia", "biología"]:
        mensaje = (
            "Recomendaciones de sitios y creadores relacionados con biologia\n"
            "• Khan Academy Biology\n"
            "• Amoeba Sisters\n"
            "• BioInteractive\n"
            "• Estudiar con diagramas y flashcards."
        )

    elif materia in ["quimica", "química"]:
        mensaje = (
            "Recomendaciones de sitios de quimica\n"
            "• The Organic Chemistry Tutor\n"
            "• Khan Academy Chemistry\n"
            "• ChemGuide\n"
            "• Resolver muchos ejercicios."
        )

    elif materia in ["fisica", "física"]:
        mensaje = (
            "Recomendaciones de sitios para estudiar fisica\n"
            "• The Organic Chemistry Tutor\n"
            "• Khan Academy Physics\n"
            "• Physics Classroom\n"
            "• Practicar problemas paso a paso."
        )

    elif materia in ["ingles", "inglés", "frances", "francés"]:
        mensaje = (
            "Recomendaciones de sitios para aprender y estudiar idiomas\n"
            "• Duolingo\n"
            "• BBC Languages\n"
            "• Ver series o videos en el idioma\n"
            "• Practicar un poco todos los días."
        )

    elif materia in ["programacion", "programación", "informatica", "informática"]:
        mensaje = (
            "Recomendaciones de sitios con estudio de programacion\n"
            "• W3Schools\n"
            "• freeCodeCamp\n"
            "• GeeksforGeeks\n"
            "• Aprender construyendo proyectos."
        )

    else:
        mensaje = (
            f"No tengo sitios para poder practicar '{materia}', "
            "pero te recomiendo buscar videos educativos"
            "y hacer resúmenes."
        )

    await ctx.send(mensaje)


@bot.command()
async def cronograma(ctx):
    await ctx.send("¿Cuántas materias necesitas estudiar hoy?")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    cantidad_msg = await bot.wait_for("message", check=check)
    cantidad = int(cantidad_msg.content)

    materias = []

    for i in range(cantidad):
        await ctx.send(f"¿Cuál es la materia {i + 1}?")
        materia_msg = await bot.wait_for("message", check=check)
        materia = materia_msg.content

        await ctx.send(
            f"Cuántos minutos le dedicaras a {materia}?"
        )
        tiempo_msg = await bot.wait_for("message", check=check)
        tiempo = int(tiempo_msg.content)

        materias.append({
            "materia": materia,
            "tiempo": tiempo
        })

    mensaje = "Tu cronograma de estudio:\n\n"

    for item in materias:
        mensaje += f"{item['materia']}\n"

        minutos_restantes = item["tiempo"]

        while minutos_restantes > 0:
            if minutos_restantes > 25:
                mensaje += "• Estudia 25 minutos\n"
                minutos_restantes -= 25

                if minutos_restantes > 0:
                    mensaje += "• Descansa 5 minutos\n"
            else:
                mensaje += (
                    f"• Estudia {minutos_restantes} minutos\n"
                )
                minutos_restantes = 0

        mensaje += "\n"

    await ctx.send(mensaje)


@bot.command()
async def iniciar(ctx):
    await ctx.send(
        "Comenzando sesión de estudio."
    )

    await ctx.send(
        "Estudia durante 25 minutos."
    )

    await asyncio.sleep(25 * 60)

    await ctx.send(
        "Descansa 5 minutos."
    )

    await asyncio.sleep(5 * 60)

    await ctx.send(
        "Fin del descanso. ¡Volvamos a estudiar!"
    )


@bot.command()
async def tips(ctx):
    lista_tips = [
        "Estudia en sesiones de 25 minutos y descansa 5 minutos. Esta técnica se llama Pomodoro.",
        
        "Mantente hidratado mientras estudias. Incluso una deshidratación leve puede afectar tu concentración.",

        "Dormir entre 8 y 10 horas ayuda a consolidar la memoria y mejora el rendimiento académico.",

        "No releas solamente tus apuntes. Haz preguntas, resuelve ejercicios o utiliza flashcards.",

        "Levántate y estira tu cuerpo cada hora para reducir la fatiga y mejorar tu atención.",

        "Pon tu celular en modo 'No molestar' o déjalo lejos mientras estudias. Reducir las distracciones mejora mucho tu concentración.",

        "Antes de empezar a estudiar, define una meta específica, como 'resolver 10 ejercicios' o 'terminar el capítulo 3'. Tener objetivos claros aumenta la motivación.",

        "Repasa el contenido varias veces a lo largo de los días en lugar de estudiar todo la noche anterior. La repetición espaciada ayuda a recordar mejor la información."
    ]

    tip = random.choice(lista_tips)

    await ctx.send(
        f"Aca de dejo un tip de estudio\n{tip}"
    )


metas = []


@bot.command()
async def metas(ctx):
    await ctx.send(
        "¿Cuál es la meta que quieres lograr esta semana?"
    )

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    respuesta = await bot.wait_for("message", check=check)

    meta = respuesta.content

    metas.append({
        "usuario": ctx.author,
        "meta": meta
    })

    await ctx.send(
        f"Meta registrada!\n\n"
        f"Meta: {meta}\n"
        f"Te preguntaré cómo vas con ella cada 3 días"
    )

    await asyncio.sleep(3 * 24 * 60 * 60)

    await ctx.author.send(
        f"📈 ¿Cómo va tu meta?\n\n"
        f"🎯 {meta}\n\n"
        f"Responde con:\n"
        f"• completada\n"
        f"• en progreso\n"
        f"• necesito ayuda"
    )

    seguimiento = await bot.wait_for("message", check=check)

    estado = seguimiento.content.lower()

    if estado == "completada":
        await ctx.author.send(
            "Perfecto! ojala puedas seguir cumpliendolas"
        )

    elif estado == "en progreso":
        await ctx.author.send(
            "Maten este paso y podras completarla!"
        )

    elif estado == "necesito ayuda":
        await ctx.author.send(
            "Intenta dividir la meta en pasos más pequeños y pedir apoyo si lo necesitas"
        )


consejos = {
    "estres": {
        "tips": [
            "Haz respiraciones profundas durante 1 o 2 minutos.",
            "Organiza tus tareas por prioridad.",
            "Tómate pausas cortas para despejar tu mente."
        ],
        "motivacion": "Has superado desafíos antes. Puedes con este también."
    },

    "ansiedad por examenes": {
        "tips": [
            "Divide el estudio en sesiones pequeñas.",
            "Prioriza dormir bien antes del examen.",
            "Concéntrate en lo que puedes controlar: tu preparación."
        ],
        "motivacion": "Un examen mide tu conocimiento en un momento, no tu valor como persona."
    },

    "falta de motivacion": {
        "tips": [
            "Establece metas pequeñas y alcanzables.",
            "Celebra cada avance, por pequeño que sea.",
            "Comparte tus objetivos con alguien de confianza."
        ],
        "motivacion": "La motivación muchas veces surge después de empezar."
    },

    "cansancio": {
        "tips": [
            "Bebe agua y aliméntate adecuadamente.",
            "Intenta mantener horarios regulares de sueño.",
            "Descansa un momento antes de seguir estudiando."
        ],
        "motivacion": "Descansar también es parte del progreso."
    },

    "procrastinacion": {
        "tips": [
            "Empieza con solo 5 minutos de trabajo.",
            "Aleja las distracciones durante ese tiempo.",
            "Divide la tarea en partes más pequeñas."
        ],
        "motivacion": "No necesitas hacerlo perfecto; solo necesitas comenzar."
    }
}


@bot.command()
async def ayuda(ctx):
    await ctx.send(
        "¿Qué situación describe mejor cómo te sientes ahora mismo?\n\n"
        "• estrés\n"
        "• ansiedad por examenes\n"
        "• falta de motivacion\n"
        "• cansancio\n"
        "• procrastinacion\n"
        "• otro"
    )

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    respuesta = await bot.wait_for("message", check=check)

    problema = respuesta.content.lower()

    if problema in consejos:
        datos = consejos[problema]

        mensaje = "Algunas recomendaciones:\n"

        for tip in datos["tips"]:
            mensaje += f"{tip}\n"

        mensaje += (
            f"\n{datos['motivacion']}\n\n"
            "Recuerda que pedir ayuda a personas de confianza "
            "también es una fortaleza"
        )

    else:
        mensaje = (
            "Gracias por compartir cómo te sientes\n\n"
            "• Trata de descansar un poco\n"
            "• Divide tus responsabilidades en pasos pequeños\n\n"
        )

    await ctx.send(mensaje)


bot.run(TOKEN)
