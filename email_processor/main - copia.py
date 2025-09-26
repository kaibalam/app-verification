from fastapi import FastAPI, UploadFile, File, Form, HTTPException
import pandas as pd
import os
import io
import traceback
import re
from datetime import datetime
from fastapi import FastAPI, Depends
# from auth_service import authenticate_user

app = FastAPI()

# Lista de correos válidos
DOMINIOS_VALIDOS = {
    "hotmail.com",
    "hotmail.es",
    "yahoo.com",
    "yahoo.es",
    "gmail.com",
    "outlook.com",
    "outlook.es",
    "yahoo.es",
    "live.com",
    "live.com.mx",
    "icloud.com",
    "me.com",
    "mac.com",
    "natr.com",
    "msn.com",
}

usuarios_invalidos = {
    "notienemail",
    "noaplica",
    "noemail",
    "none",
    "notiene",
}

DOMINIOS_CORRECCION = {
    "hotmail.c": "hotmail.com",
    "hotmail.co": "hotmail.com",
    "ghotmail.com": "hotmail.com",
    "hotmail,com": "hotmail.com",
    "hot mail.com": "hotmail.com",
    "jhotmail.com": "hotmail.com",
    "hotmai.com": "hotmail.com",
    "hotmal.com": "hotmail.com",
    "hotmail.mx": "hotmail.com",
    "hotmaill.com": "hotmail.com",
    "homel.com": "hotmail.com",
    "hotmil.com": "hotmail.com",
    "hormail.com": "hotmail.com",
    "hootmail.es": "hotmail.com",
    "4hotmail.com": "hotmail.com",
    "homail.c": "hotmail.com",
    "hotmial.com": "hotmail.com",
    "homail.com": "hotmail.com",
    "hot.mail.com": "hotmail.com",
    "hotmail.com.c": "hotmail.com",
    "hotmail.com.com": "hotmail.com",
    "hotail.com": "hotmail.com",
    "hotmail.cpm": "hotmail.com",
    "hotmai.co": "hotmail.com",
    "hotmai.com": "hotmail.com",
    "hotmail.ec": "hotmail.com",
    "hotmail.co.uk": "hotmail.com",
    "hotmail.com.": "hotmail.com",
    "homtail.com": "hotmail.com",
    "hotmail.e": "hotmail.com",
    "hotmail.it": "hotmail.com",
    "hotamail.com": "hotmail.com",
    "hootmail.com": "hotmail.com",
    "jotmail.com": "hotmail.com",
    "holtmail.es": "hotmail.com",
    "hotmail.com.do": "hotmail.com",
    "hotmail.ese": "hotmail.com",
    "hotmail.comi": "hotmail.com",
    "hotmial.c": "hotmail.com",
    "holtmail.com": "hotmail.com",
    "hatmail.com": "hotmail.com",
    "hoamil.com": "hotmail.com",
    "hotmail.con": "hotmail.com",
    "hotmail com": "hotmail.com",
    "hotmailcom": "hotmail.com",
    "hotmail.com.x": "hotmail.com",
    "hotmail. com": "hotmail.com",
    "hotmaol.es": "hotmail.com",
    "hotmail.com.mx": "hotmail.com",
    "hotmali.com": "hotmail.com",
    "hotmail.fr": "hotmail.com",
    "hotmail.cm": "hotmail.com",
    "hotlook.com": "hotmail.com",
    "hotmaill.es": "hotmail.com",
    "hotmnail.com": "hotmail.com",
    "hotnail.com": "hotmail.com",
    "hotamil.com": "hotmail.com",
    "hotamail.es": "hotmail.com",
    "hotmail.com.co": "hotmail.com",
    "hotmaol.com": "hotmail.com",
    "hotmailo.com": "hotmail.com",
    "hitmail.es": "hotmail.com",
    "hotmiail.com": "hotmail.com",
    "hotma.com": "hotmail.com",
    "hotmsil.com": "hotmail.com",
    "hotmail.om": "hotmail.com",
    "hotmail.comm": "hotmail.com",
    "hotmailc.om": "hotmail.com",
    "hotmailk.com": "hotmail.com",
    "hotmailc.com": "hotmail.com",
    "htoamil.com": "hotmail.com",
    "hotmaiel.com": "hotmail.com",
    "hmail.con": "hotmail.com",
    "hotmail.com.ar": "hotmail.com",
    "hotmail.comkra": "hotmail.com",
    "homeil.com": "hotmail.com",
    "hotmai.es": "hotmail.com",
    "hortmaol.com": "hotmail.com",
    "hotmaiil.com": "hotmail.com",
    "hotmsil.com": "hotmail.com",
    "hotmails.com": "hotmail.com",
    "hotmaiol.com": "hotmail.com",
    "hotmail.cpom": "hotmail.com",
    "hotmail.ccom": "hotmail.com",
    "hotmaul.com": "hotmail.com",
    "hotmcil.com": "hotmail.com",
    "jotmial.com": "hotmail.com",
    "hotmao.com": "hotmail.com",
    "hotmalil.com": "hotmail.com",
    "hotmail.com.mx": "hotmail.com",
    "hotmail.cl": "hotmail.com",
    "hotamil.es": "hotmail.com",
    "hotmaio.com": "hotmail.com",
    "hotmail.coim": "hotmail.com",
    "homeli.com": "hotmail.com",
    "hotmai.commx": "hotmail.com",
    "hotmail.comq": "hotmail.com",
    "hotmai.comc": "hotmail.com",
    "hotamial.com": "hotmail.com",
    "otmail.com": "hotmail.com",
    "gmail.c": "gmail.com",
    "gmail.co": "gmail.com",
    "gmel.com": "gmail.com",
    "gamil.com": "gmail.com",
    "gimail.com": "gmail.com",
    "gmail.comm": "gmail.com",
    "gmail..com": "gmail.com",
    "gmail,com": "gmail.com",
    "gmail.ccom": "gmail.com",
    "gmail": "gmail.com",
    "gmail.com5075538758": "gmail.com",
    "gmial.com": "gmail.com",
    "gmil.com": "gmail.com",
    "gmail.es": "gmail.com",
    "gmal.com": "gmail.com",
    "gemail.com": "gmail.com",
    "gamail.com": "gmail.com",
    "gmai.com": "gmail.com",
    "gomail.com": "gmail.com",
    "gmail.comn": "gmail.com",
    "gmail com": "gmail.com",
    "gmail.om": "gmail.com",
    "gamail.com": "gmail.com",
    "gmail.com+": "gmail.com",
    "gmail.com,": "gmail.com",
    "gmail-.com": "gmail.com",
    "lgmail.com": "gmail.com",
    " gmail.com": "gmail.com",
    "gamil,com": "gmail.com",
    "gmial.c": "gmail.com",
    "gmailcom": "gmail.com",
    "gmaill.com": "gmail.com",
    "gmailo.com": "gmail.com",
    "gmail.com.mx": "gmail.com",
    "gmail.coom": "gmail.com",
    "gmail.vom": "gmail.com",
    "gmail.con": "gmail.com",
    "gmeil.com": "gmail.com",
    "gamicl.co": "gmail.com",
    "ymail.com": "gmail.com",
    "gimel.com": "gmail.com",
    "gimail,com": "gmail.com",
    "gmail.com.gt": "gmail.com",
    "gmaiel.com": "gmail.com",
    "gmsil.com": "gmail.com",
    "imel.com": "gmail.com",
    "jimeil.com": "gmail.com",
    "gmiual.com": "gmail.com",
    "gnail.com": "gmail.com",
    "gmaail.com": "gmail.com",
    "ymeil.com": "gmail.com",
    "gmaiil.com": "gmail.com",
    "gmail.cpm": "gmail.com",
    "gmasil.com": "gmail.com",
    "gmael.com": "gmail.com",
    "gmail.comy": "gmail.com",
    "gmail.comla": "gmail.com",
    "gmaio.com": "gmail.com",
    "gmail.ocm": "gmail.com",
    "gmail.conm": "gmail.com",
    "gmsul.com": "gmail.com",
    "gmaail.com": "gmail.com",
    "gmailc.om": "gmail.com",
    "gmail.comk": "gmail.com",
    "gmali.com": "gmail.com",
    "gmamil.com": "gmail.com",
    "gmail.cim": "gmail.com",
    "gmel.coom": "gmail.com",
    "gmail.commx": "gmail.com",
    "gmail.xom": "gmail.com",
    "gmail.comcom": "gmail.com",
    "gimal.com": "gmail.com",
    "gmaul.com": "gmail.com",
    "gmaiala.com": "gmail.com",
    "gmaik.com": "gmail.com",
    "gm.ail.com": "gmail.com",
    "gmsil.com": "gmail.com",
    "gamial.com": "gmail.com",
    "gmsal.com": "gmail.com",
    "gmeil.com.mx": "gmail.com",
    "gmailc.com": "gmail.com",
    "gmaile.com": "gmail.com",
    "gmail.comnueva": "gmail.com",
    "gmaiul.com": "gmail.com",
    "g.ail.com": "gmail.com",
    "gmaol.com": "gmail.com",
    "gmail.commavhachi": "gmail.com",
    "gmail.comcut": "gmail.com",
    "gmaoil.com": "gmail.com",
    "gmail.com.": "gmail.com",
    "mail.com.": "gmail.com",
    "mail.com": "gmail.com",
    "yahoo.com.mx": "yahoo.com",
    "yahoo.com.ar": "yahoo.com",
    "yahoo.c": "yahoo.com",
    "yahoo.com.or": "yahoo.com",
    "4oyahoo.com": "yahoo.com",
    "yahoo,es": "yahoo.es",
    "yahoo,com": "yahoo.com",
    "yaoo.com": "yahoo.com",
    "yahoo. com": "yahoo.com",
    "yaho.es": "yahoo.es",
    "hayoo.c": "yahoo.com",
    "yohoo.es": "yahoo.es",
    "yahoo.com.co": "yahoo.com",
    "yhoo.com": "yahoo.com",
    "yahho.com": "yahoo.com",
    "yahoo.mx": "yahoo.com",
    "yahoo.commx": "yahoo.com",
    "yahho.com.x": "yahoo.com",
    "yahoo.comx": "yahoo.com",
    "yahoo.comjj": "yahoo.com",
    "jahoo.com": "yahoo.com",
    "yahoo.de": "yahoo.com",
    "yaho.com": "yahoo.com",
    "yahooo.com": "yahoo.com",
    "yahaa.com": "yahoo.com",
    "yahoo.ec": "yahoo.com",
    "yahou.com": "yahoo.com",
    "yahooo.es": "yahoo.es",
    "jahoo.ec": "yahoo.com",
    "yahoo.fr": "yahoo.com",
    "yahoo.con": "yahoo.com",
    "yaoo.es": "yahoo.es",
    "yahoo.co": "yahoo.com",
    "yohoo.com": "yahoo.com",
    "hayoo.com": "yahoo.com",
    "yahohoo.es": "yahoo.es",
    "yahhoo.es": "yahoo.es",
    "yahoooo.com": "yahoo.com",
    "yhoo.es": "yahoo.com",
    "yahoo.it": "yahoo.com",
    "yahoo.cs": "yahoo.com",
    "hayoo.es": "yahoo.es",
    "yahoo.co.mx": "yahoo.com",
    "yhaoo.com": "yahoo.com",
    "yahaoo.com": "yahoo.com",
    "hahoo.com": "yahoo.com",
    "yahoo.com.au": "yahoo.com",
    "gahoo.com": "yahoo.com",
    "yagoo.com": "yahoo.com",
    "yahoo..com": "yahoo.com",
    "outlook.c": "outlook.com",
    "outlook.cl": "outlook.com",
    "outlook,com": "outlook.com",
    "outlook.co": "outlook.com",
    "autlook.es": "outlook.com",
    "oulook.es": "outlook.es",
    "oulot.com": "outlook.com",
    "outloock.com": "outlook.com",
    "autlooh.com": "outlook.com",
    "18outlook.com": "outlook.com",
    "outtlook.com": "outlook.com",
    "outlokk.com": "outlook.com",
    "outclook.com": "outlook.com",
    "outlok.com": "outlook.com",
    "ounlook.com": "outlook.com",
    "outloof.com": "outlook.com",
    "outlok.es": "outlook.es",
    "outlook.pa": "outlook.com",
    "oulook.com": "outlook.com",
    "outook.com": "outlook.com",
    "outleok.com": "outlook.com",
    "outlook.jp": "outlook.com",
    "outlook.con": "outlook.com",
    "autlook.com": "outlook.com",
    "outloook.com": "outlook.com",
    "outloo.com": "outlook.com",
    "outlk.com": "outlook.com",
    "outhlook.es": "outlook.es",
    "dutlook.com": "outlook.com",
    "outlokk.es": "outlook.com",
    "ocluck.com": "outlook.com",
    "otlook.com": "outlook.com",
    "ootlloc.com": "outlook.com",
    "outolook.com": "outlook.com",
    "ootlk.com": "outlook.com",
    "ooulok.es": "outlook.es",
    "outllok.com": "outlook.com",
    "outloo.es": "outlook.es",
    "outllk.es": "outlook.es",
    "idoud.com": "icloud.com",
    "cloud.com": "icloud.com",
    "icloud.co": "icloud.com",
    "iclous.com": "icloud.com",
    "icoud.com": "icloud.com",
    "iclout.com": "icloud.com",
    "iclud.com": "icloud.com",
    "iclod.com": "icloud.com",
    "icolud.com": "icloud.com",
    "iclid.com": "icloud.com",
    "live.co": "live.com",
    "live.c": "live.com",
    "live.de": "live.com",
    "licve.c": "live.com",
    "4live.com": "live.com",
    "live.commx": "live.com",
    "live.con": "live.com",
    "live.cpm": "live.com",
    "lie.com": "live.com",
    "live.ca": "live.com",
    "ive.com": "live.com",
    "live.com.ar": "live.com",
    "libve.com": "live.com",
}

DOMINIOS_INVALIDOS = {
    "noemail.com",
    "nogmail",
    "nogmail.com",
    "cesar.com",
    "tec.mx",
    "2-35.tv",
    "com.mx",
    "none.com",
    "nomail.com",
    "noimail.com",
    "noemail,com",
    "mx",
    "noaplica.com",
    "2659595none.com",
    "none.com487841654",
    "none.com6258845163413",
    "none.com655656565",
    "nonme.com",
    "caal",
    "noemial.com",
    "boemail.com",
    "oemail.com",
    "notmail.com",
    "noiail.com",
    "sinmail.com",
    "noemqil.com",
    "noaplica.com",
    "noaplica.",
    "nogmial.com",
    "noemil.com",
    "noemai.com",
    "noail.com",
    "nimaul.com",
    "nogmai.com",
    "nogamil.com",
    "anoemial.com",
    "mx.com",
    "noemial.coim",
    "noemaik.com",
    "noeamil.com",
    "notiene.com",
    "noimai.com",
    "google.com",
    "noiman.com",
    "noemqail.com",
    "noameial.con",
    "noemauil.com",
    "notmial.com",
}

# Expresión regular para validar correos electrónicos
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z-]+\.[a-zA-Z]{3,}+\.[a-zA-Z]{2,}$")
CORPORATE_EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z.-]+\.[a-zA-Z]{2,}$")

# obtener la fecha y hora actual en formato YYYYMMDDHHMM
timestamp = datetime.now().strftime("%Y%m%d%H%M")

# Carpeta para guardar archivos procesados
OUTPUT_FOLDER = "procesados"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Crear carpeta para archivos procesados si no existe
os.makedirs("processed_files", exist_ok=True)


@app.get("/")
def read_root():
    return {"message": "Servidor en ejecución "}


@app.post("/upload/")
async def upoload_file(file: UploadFile = File(...)):
    file_path = f"data/{file.filename}"

    # Guardar el archivo en la carpeta "data"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    return {"message": "Archivo subido correctamente", "file_name": file.filename}


@app.post("/upload_file")
async def upload_file(file: UploadFile = File(...)):
    try:

        # Leer el archivo en un DataFrame
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))

        # Reemplazar los valores NaN con None
        df = df.where(pd.notnull(df), None)

        # Convertir a JSON (lista de diccionarios)
        data = df.to_dict(orient="records")
        print("data: {data}")

        return {"status": "success", "data": data}

    except Exception as e:
        error_message = traceback.format_exc()
        return {"status": "error", "message": str(e), "details": error_message}


@app.post("/validate-emails")
async def validate_emails(
    file: UploadFile = File(...),
    email_column: str = Form(...),
    id_column: str = Form(...),
):
    try:

        # leer el archivo Excel
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))

        # Normalizar columnas (asumiendo que la columna se llama "EmailAddress")
        df.columns = df.columns.str.strip()

        if email_column not in df.columns:
            return {
                "status": "error",
                "message": f"La columna  '{email_column}' no existe en el archivo.",
            }

        if id_column not in df.columns:
            return {
                "status": "error",
                "message": f"La columna '{id_column}' no existe en el archivo",
            }

        # lista para separar correos válidos e inválidos
        valid_emails = []
        invalid_emails = []

        for _, row in df.iterrows():
            email = str(row[email_column]).strip().lower()

            # Validar si el email está vacío o nulo
            if not email or email in ["nan", "none"]:
                invalid_emails.append(row)
                continue

            # Validar estructura del correo
            if not EMAIL_REGEX.match(email):
                invalid_emails.append(row)
                continue

            # Separar usuario y dominio
            try:
                usuario, dominio = email.split("@")
            except ValueError:
                invalid_emails.append(row)
                continue

            # Validar que el usuario no sea solo números
            if usuario.isdigit():
                invalid_emails.append(row)
                continue

            # validar que el usuario no sea inválido
            if usuario in usuarios_invalidos:
                invalid_emails.append(row)
                continue

            # validar que el dominio sea válido
            if dominio not in DOMINIOS_VALIDOS:
                invalid_emails.append(row)
                continue

            # Si pasa todas las validaciones, es un email válido
            valid_emails.append(row)

        # Crear DataFrames de correos válidos e inválidos
        df_valid = pd.DataFrame(valid_emails)
        df_invalid = pd.DataFrame(invalid_emails)

        # Guardar archivos con nombres basados en la columna de ID
        df_valid.to_excel(f"Correos_validos_{timestamp}.xlsx", index=False)
        df_invalid.to_excel(f"correos_invalidos_{timestamp}.xlsx", index=False)

        return {
            "status": "success",
            "valid_count": len(df_valid),
            "invalid_count": len(df_invalid),
            "message": "Correos validados y guardados en archivos.",
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/validate-and-correct-emails")
async def validate_and_correct_emails(
    file: UploadFile = File(...),
    email_column: str = Form(...),
    id_column: str = Form(...),
):
    try:
        # Leer el archivo Excel
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))

        # Normalizar nombres de columna
        df.columns = df.columns.str.strip()

        # Verificar si las columnas existen en el archivo
        if email_column not in df.columns:
            return {
                "status": "error",
                "message": f"La columna '{email_column}' no existe en el archivo.",
            }

        if id_column not in df.columns:
            return {
                "status": "error",
                "message": f"La columna '{id_column}' no existe en el archivo.",
            }

        # listas para separar correos válidos, inválidos y corregidos
        valid_emails = []
        invalid_emails = []
        corrected_emails = []

        for _, row in df.iterrows():
            email = str(row[email_column]).strip().lower()

            # Validaciones
            if not email or email in ["nan", "none"] or not EMAIL_REGEX.match(email):
                invalid_emails.append(row)
                continue

            try:
                usuario, dominio = email.split("@")
            except ValueError:
                invalid_emails.append(row)
                continue

            if usuario.isdigit() or usuario in usuarios_invalidos:
                invalid_emails.append(row)
                continue

            # Verificar si el dominio está mas escrito y corregirlo
            if dominio in DOMINIOS_CORRECCION:
                row[email_column] = f"{usuario}@{DOMINIOS_CORRECCION[dominio]}"
                corrected_emails.append(row)
                continue

            if dominio not in DOMINIOS_VALIDOS:
                invalid_emails.append(row)
                continue

            valid_emails.append(row)

        # Convertir listas a DataFrames
        df_valid = pd.DataFrame(valid_emails)
        df_invalid = pd.DataFrame(invalid_emails)
        df_corrected = pd.DataFrame(corrected_emails)

        # Guardar archivos con la fecha y hora en el nombre
        df_valid.to_excel(f"correos_validos_{timestamp}.xlsx", index=False)
        df_invalid.to_excel(f"correos_invalidos_{timestamp}.xlsx", index=False)
        df_corrected.to_excel(f"correos_corregidos_{timestamp}.xlsx", index=False)

        return {
            "status": "success",
            "valid_count": len(df_valid),
            "invalid_count": len(df_invalid),
            "corrected_count": len(df_corrected),
            "message": f"Correos validados, corregidos y guardados en arhcivos con timestamp {timestamp}.",
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/procesar_archivo/")
async def procersar_archivo(
    file: UploadFile = File(...),
    email_column: str = Form(...),
    id_column: str = Form(...),
):
    try:
        # Leer el archivo Excel en un DataFrame
        df = pd.read_excel(file.file)

        # Validar que las columnas existan en el archivo
        if email_column not in df.columns or id_column not in df.columns:
            raise HTTPException(
                status_code=400,
                detail="columnas especificadas no encontradas en el archivo.",
            )

        # Crear DataFrames para los distintos conjuntos de correos
        correos_validos = []
        correos_corregidos = []
        correos_invalidos = []

        for _, row in df.iterrows():
            email = str(row[email_column]).strip().lower()

            # Verificar si el correo es nulo o vacio
            if not email or email == "nan":
                correos_invalidos.append(row)
                continue

            # Separar usuario y dominio
            if "@" not in email:
                correos_invalidos.append(row)
                continue

            usuario, dominio = email.split("@", 1)
            dominio = dominio.strip().lower()

            print(f"[DEBUG] Evaluando email {email} | Dominio {dominio}")

            # Validar si el dominio es inválido
            if dominio in DOMINIOS_INVALIDOS or dominio.isnumeric():
                print(f"[DEBUG] Dominio inválido: {dominio}")
                correos_invalidos.append(row)
                continue

            # Corregir el dominio si existe en el diccionario de corrección
            if dominio in DOMINIOS_CORRECCION:
                correo_corregido = f"{usuario}@{DOMINIOS_CORRECCION[dominio]}"
                print(f"[CORRECCION] {email} -> {correo_corregido}")
                row[email_column] = correo_corregido
                correos_corregidos.append(row)

            # Validar si el dominio es permitido
            elif any(dominio.endswith(d) for d in DOMINIOS_VALIDOS):
                print(f"correo válido: {email}")
                correos_validos.append(row)
            else:
                correos_invalidos.append(row)

        # Unir los correos corregidos con los válidos
        correos_finales = correos_corregidos + correos_validos

        # Filtrar correos inválidos contra dominios inválidos y agregar los restantes a los válidos
        correos_invalidos_filtrados = []
        for row in correos_invalidos:
            email = str(row[email_column]).strip().lower()

            if "@" not in email:
                print(f"no cumple con el formato minimo con @ {email}")
                correos_invalidos.append(row)
                break

            # Separar usuario y dominio de manera segura
            partes = email.split("@", 1)

            if len(partes) != 2:
                correos_invalidos_filtrados.append(row)
                continue

            usuario, dominio = partes

            if dominio in DOMINIOS_INVALIDOS:
                print(f"Correo inválido: {email}")
                correos_invalidos_filtrados.append(row)
                continue

            if CORPORATE_EMAIL_REGEX.match(email):
                print(f"correo agregado a los finales: {usuario}@{dominio}")
                correos_finales.append(row)
            else:
                print(
                    f"invalidos filtrados: {usuario}@{dominio}"
                )
                correos_invalidos_filtrados.append(row)

        # Corvertir listas a DataFrames
        df_validos = pd.DataFrame(correos_validos)
        print(f"DataFrame para válidos")
        df_corregidos = pd.DataFrame(correos_corregidos)
        df_invalidos = pd.DataFrame(correos_invalidos)
        df_finales = pd.DataFrame(correos_finales)
        df_invalidos_filtrados = pd.DataFrame(correos_invalidos_filtrados)
        df_duplicados = df_finales[df_finales.duplicated(subset=[id_column, email_column], keep=False)]

        # Eliminar duplicados antes de guardar
        print(f"borrando duplicados validos...")
        df_validos.drop_duplicates(subset=[id_column, email_column], inplace=True)
        print(f"duplicados válidos borrados")
        print(f"borrando duplicados corregidos...")
        df_corregidos.drop_duplicates(subset=[id_column, email_column], inplace=True)
        print(f"duplicados corregidos borrados ")
        print(f"borrando duplicados de los finales")
        df_finales.drop_duplicates(subset=[id_column, email_column], inplace=True)
        print(f"finales duplicados borrados")
        print(f"borrando invalidos duplicados...")
        df_invalidos_filtrados.drop_duplicates(
            subset=[id_column, email_column], inplace=True
        )
        print(f"filtrados inválidos duplicados borrados.")
        print(f"borrando duplicados de los duplicados")
        df_duplicados.drop_duplicates(subset=[id_column, email_column], inplace=True)

        # Obtener la cantidad de duplicados eliminados
        total_duplicados = len(df_duplicados)

        # Guardar archivos con formato correcto
        validos_paht = os.path.join(OUTPUT_FOLDER, f"correos_validos_{timestamp}.xlsx")
        corregidos_paht = os.path.join(
            OUTPUT_FOLDER, f"correos_corregidos_{timestamp}.xlsx"
        )
        invalidos_paht = os.path.join(
            OUTPUT_FOLDER, f"correos_invalidos_{timestamp}.xlsx"
        )
        finales_paht = os.path.join(
            OUTPUT_FOLDER, f"correos_finales_{timestamp}.xlsx"
            )
        invalidos_filtrados_paht = os.path.join(
            OUTPUT_FOLDER, f"correos_filtrados_invalidos_{timestamp}.xlsx"
        )
        duplicados_path = os.path.join(
            OUTPUT_FOLDER, f"correos_duplicados_{timestamp}.xlsx"
        )

        df_validos.to_excel(validos_paht, index=False)
        df_corregidos.to_excel(corregidos_paht, index=False)
        df_invalidos.to_excel(invalidos_paht, index=False)
        df_finales.to_excel(finales_paht, index=False)
        df_invalidos_filtrados.to_excel(invalidos_filtrados_paht, index=False)
        df_duplicados.to_excel(duplicados_path, index=False)

        total_finales = len(correos_finales)
        total_invalidos = len(correos_invalidos_filtrados)

        return {
            "status": "success",
            "message": "Arvhico procesado correcamente",
            "files": {
                "valid": validos_paht,
                "corrected": corregidos_paht,
                "invalid": invalidos_paht,
                "duplicates": duplicados_path,
                "invalid_filter": invalidos_filtrados_paht,
                "final": finales_paht,
            },
            "amount": {
                "valid": len(correos_validos),
                "corrected": len(correos_corregidos),
                "invalid": len(correos_invalidos),
                "invalid_filter": len(correos_invalidos_filtrados),
                "valid_filter": len(correos_invalidos) - len(correos_invalidos_filtrados),
                "final": len(correos_finales),
                "totals": {
                    "enter_registers": len(df),
                    "droped_duplicates": total_duplicados,
                    "output_registers": total_finales + total_invalidos 
                }
            },
            
        }
    except Exception as e:
        print(f"Error en: {e.__cause__}")
        raise HTTPException(status_code=500, detail=str(e))

