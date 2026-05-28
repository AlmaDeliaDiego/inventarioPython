import mysql.connector as db
from mysql.connector.pooling import MySQLConnectionPool
import json
from datetime import datetime
config = {
    'user': 'root',
    'password': '',
    'host': 'localhost',
    'port': '3306',
    'database': 'tienda',
    'raise_on_warnings': True
}

# POOL DE CONEXIONES
pool = MySQLConnectionPool(
    pool_name="mi_pool",
    pool_size=5,
    **config
)

# Mensajes
def pedir_texto(mensaje):
    while True:
        texto = input(mensaje).strip()
        if texto == "":
            print("No se permiten campos vacíos")
        else:
            return texto
        
def pedir_entero(mensaje):
    while True:
        try:
            numero = int(input(mensaje))
            if numero < 0:
                print("Ingrese un número positivo")
            else:
                return numero
        except ValueError:
            print("Ingrese un número entero válido")

def pedir_float(mensaje):
    while True:
        try:
            numero = float(input(mensaje))
            if numero <= 0:
                print("Ingrese un número mayor a 0")
            else:
                return numero
        except ValueError:
            print("Ingrese un número válido")         
# Historial
def crear_log(mensaje):
    try:
        with open("historial.log","a",encoding="utf8") as archivo:
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            archivo.write(f"[{fecha}] {mensaje}\n")
    except Exception as error:
        print(
            f"Error al crear log: {error}"
        )
# INSERTAR PRODUCTO
def insertar():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        producto = pedir_texto("Nombre del producto: ")
        precio = pedir_float("Precio: ")
        unidades = pedir_entero("Unidades: ")
        
        query = """
        INSERT INTO t_producto(producto, precio, unidades)
        VALUES(%s,%s,%s)
        """
        
        valores = (producto,precio,unidades)
        cursor.execute(query,valores)
        conexion.commit()
        
        print("Producto insertado correctamente")
        crear_log(f"INSERT -> Producto agregado: {producto}")
        
    except Exception as error:
        print(f"Error: {error}")
        conexion.rollback()
    finally:
        cursor.close()
        conexion.close()
# MOSTRAR PRODUCTOS
def mostrar():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        query = """
        SELECT * FROM t_producto
        """
        cursor.execute(query)
        datos = cursor.fetchall()
        
        print("\n" + "-" * 50)
        print("PRODUCTOS")
        print("-" * 50)
        
        if len(datos) == 0:
            print("No hay productos registrados")
            return
        for fila in datos:
            print(fila)
    except Exception as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        conexion.close()
# ACTUALIZAR PRODUCTO
def actualizar():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        id_producto = pedir_entero("ID del producto a actualizar: ")
        query_verificar = """
        SELECT * FROM t_producto
        WHERE id_producto = %s
        """
        cursor.execute(query_verificar,(id_producto,))
        producto_existente = cursor.fetchone()
        if producto_existente is None:
            print("Ese ID no existe")
            return
        producto = pedir_texto("Nuevo nombre del producto: ")
        precio = pedir_float("Nuevo precio: ")
        unidades = pedir_entero("Nuevas unidades: ")
        
        query = """
        UPDATE t_producto
        SET producto=%s,
            precio=%s,
            unidades=%s
        WHERE id_producto=%s
        """
        valores = (producto,precio,unidades,id_producto)
        cursor.execute(query,valores)
        conexion.commit()
        print("Producto actualizado correctamente")
        crear_log(f" UPDATE -> ID {id_producto}")
    except Exception as error:
        print(f"Error: {error}")
        conexion.rollback()
    finally:
        cursor.close()
        conexion.close()      
# ELIMINAR PRODUCTO
def eliminar():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        id_producto = pedir_entero("ID del producto a eliminar: ")
        query_verificar = """
        SELECT * FROM t_producto
        WHERE id_producto = %s
        """
        cursor.execute(query_verificar,(id_producto,))
        producto_existente = cursor.fetchone()
        if producto_existente is None:
            print("Ese ID no existe")
            return
        query = """
        DELETE FROM t_producto
        WHERE id_producto=%s
        """
        cursor.execute(query,(id_producto,))
        conexion.commit()
        print("Producto eliminado correctamente")
        crear_log(f"DELETE -> ID {id_producto}")
    except Exception as error:
        print(f"Error: {error}")
        conexion.rollback()
    finally:
        cursor.close()
        conexion.close()
# VER HISTORIAL
def ver_historial():
    try:
        with open("historial.log","r",encoding="utf8") as archivo:
            contenido = archivo.read()
            print("\n===== HISTORIAL =====")
            if contenido.strip() == "":
                print("No hay historial")
            else:
                print(contenido)
    except FileNotFoundError:
        print("No existe historial")   
# RESPALDO JSON
def respaldo_json():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        query = """
        SELECT * FROM t_producto
        """
        cursor.execute(query)
        datos = cursor.fetchall()
        
        lista_productos = []
        for fila in datos:
            producto = {
                "id_producto": fila[0],
                "producto": fila[1],
                "precio": fila[2],
                "unidades": fila[3]
            }
            lista_productos.append(producto)
        with open("respaldo.json","w",encoding="utf8") as archivo:
            json.dump(lista_productos,archivo,indent=4)
            
        print("Respaldo JSON creado correctamente")
        crear_log("BACKUP -> JSON creado")
    except Exception as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        conexion.close()
# RESTAURAR JSON
def restaurar_json():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        with open("respaldo.json","r",encoding="utf8") as archivo:
            datos = json.load(archivo)
            
        cursor.execute("TRUNCATE TABLE t_producto")
        for producto in datos:
            query = """
            INSERT INTO t_producto
            (
                id_producto,
                producto,
                precio,
                unidades
            )
            VALUES(%s,%s,%s,%s)
            """
            valores = (
                producto["id_producto"],
                producto["producto"],
                producto["precio"],
                producto["unidades"]
            )
            cursor.execute(query,valores)
        conexion.commit()
        print("Base de datos restaurada")
        crear_log("RESTORE -> JSON restaurado")
    except FileNotFoundError:
        print("No existe respaldo.json")
    except Exception as error:
        print(f"Error: {error}")
        conexion.rollback()
    finally:
        cursor.close()
        conexion.close()
# TRUNCAR TABLA
def truncar_tabla():
    conexion = pool.get_connection()
    cursor = conexion.cursor()
    try:
        confirmar = input("¿Seguro que deseas borrar TODOS los productos? (s/n): ").lower()
        if confirmar != "s":
            print("Operación cancelada")
            return
        cursor.execute("TRUNCATE TABLE t_producto")
        conexion.commit()
        
        print("Tabla vaciada correctamente")
        crear_log("TRUNCATE -> Tabla vaciada")
    except Exception as error:
        print(f"Error: {error}")
        conexion.rollback()
    finally:
        cursor.close()
        conexion.close()
        
def menu():
    while True:
        print("\n" + "=" * 50)
        print(
            " SISTEMA DE INVENTARIO "
            .center(50)
        )
        print("=" * 50)
        print("1. Insertar producto")
        print("2. Mostrar productos")
        print("3. Actualizar producto")
        print("4. Eliminar producto")
        print("5. Ver historial")
        print("6. Crear respaldo JSON")
        print("7. Restaurar respaldo JSON")
        print("8. Truncar tabla")
        print("9. Salir")

        opcion = input(
            "Seleccione una opción: "
        )
        if opcion == "1":
            insertar()
        elif opcion == "2":
            mostrar()
        elif opcion == "3":
            actualizar()
        elif opcion == "4":
            eliminar()
        elif opcion == "5":
            ver_historial()
        elif opcion == "6":
            respaldo_json()
        elif opcion == "7":
            restaurar_json()
        elif opcion == "8":
            truncar_tabla()
        elif opcion == "9":
            print("Saliendo...")
            break
        else:
            print("Opción inválida")
try:
    menu()
except Exception as error:
    print(f"Se generó un error: {error}")
print("Programa finalizado")