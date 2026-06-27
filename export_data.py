"""Genera un dump SQL (esquema + datos) de la base local para importar en PythonAnywhere.

Uso: python export_data.py > prode_mundial_dump.sql
"""
import pymysql

from config import Config

TABLAS = ["Roles", "Usuarios", "Equipos", "Partidos", "UsuariosEncuentros"]


def main():
    conn = pymysql.connect(
        host=Config.DB_HOST,
        port=int(Config.DB_PORT),
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset="utf8mb4",
    )
    cur = conn.cursor()

    print("SET FOREIGN_KEY_CHECKS=0;")
    print("SET NAMES utf8mb4;")
    print()

    for tabla in TABLAS:
        cur.execute(f"SHOW CREATE TABLE `{tabla}`")
        _, create_stmt = cur.fetchone()
        print(f"DROP TABLE IF EXISTS `{tabla}`;")
        print(create_stmt + ";")
        print()

    for tabla in TABLAS:
        cur.execute(f"SELECT * FROM `{tabla}`")
        columnas = [d[0] for d in cur.description]
        filas = cur.fetchall()
        if not filas:
            continue
        cols_sql = ", ".join(f"`{c}`" for c in columnas)
        print(f"-- Datos de {tabla}")
        for fila in filas:
            valores = ", ".join(_sql_valor(v) for v in fila)
            print(f"INSERT INTO `{tabla}` ({cols_sql}) VALUES ({valores});")
        print()

    print("SET FOREIGN_KEY_CHECKS=1;")
    conn.close()


def _sql_valor(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return str(v)
    texto = str(v).replace("\\", "\\\\").replace("'", "\\'")
    return f"'{texto}'"


if __name__ == "__main__":
    main()
