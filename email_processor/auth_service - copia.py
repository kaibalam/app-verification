from ldap3 import Server, Connection, ALL
from fastapi import HTTPException

LDAP_SERVER = "ldap://tu-servidor-ldap"
LDAP_BASE_DN =  "ou=users,dc=example,dc=com"

def authenticate_user(username: str, password: str):
    try:
        server = Server(LDAP_SERVER, get_info=ALL)
        conn = Connection(server, f"cn={username},{LDAP_BASE_DN}", password, auto_bind=True)

        if conn.bound:
            return {"message": "Autentication successful", "username": username}
        else:
            raise HTTPException(status_code=401, detail="It can't authenticate")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication fails: {str(e)}")