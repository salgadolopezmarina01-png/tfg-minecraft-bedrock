# TFG – Servidor de Minecraft Cross-Play (Java + Bedrock)

Este repositorio recoge la configuración y los scripts de utilidad de la **versión *cross-play*** de mi servidor de Minecraft (Trabajo de Fin de Grado), adaptada para que jugadores de **Minecraft: Java Edition** y **Minecraft: Bedrock Edition** (PC, tablet/iPad y móvil) puedan conectarse al mismo mundo de minijuegos.

La arquitectura parte de un servidor **Paper `1.21.8`** con **GeyserMC** y **Floodgate** como capa de interoperabilidad entre ambas ediciones, junto con un broker MQTT (**Eclipse Mosquitto**) para mensajería/telemetría.

> **Nota sobre los archivos del servidor:** Por tamaño y seguridad (claves, `server.properties`, librerías y mundos), este repositorio **no incluye** la carpeta completa del servidor de Minecraft ni los archivos `.jar` o paquetes de recursos. Es necesario disponer de ellos en local en la ruta montada como volumen en Docker Compose (por ejemplo, `MinecraftCrossServer/`).

---

## Estructura del repositorio

```text
.
├── geyser-config/
│   └── apd_discs.json              # Definición de discos personalizados para Geyser
├── minecraft-tfg/
│   ├── docker-compose.yml          # Despliegue principal: versión cross-play (Java + Bedrock)
│   ├── docker-compose-java.yml     # Despliegue alternativo: versión solo Java
│   └── mosquitto.conf              # Configuración del broker MQTT (Eclipse Mosquitto)
├── scripts/
│   ├── convert_pack.py             # Conversión/adaptación del paquete de recursos para Bedrock
│   ├── count_world_elements.py     # Conteo y revisión de elementos del mundo
│   ├── generate_geyser_discs.py    # Generación de la configuración de discos para Geyser
│   └── update_pack_discs.py        # Actualización de los discos en el paquete de recursos
├── docker-compose-1.21.8.yml       # Archivo Compose de referencia en la raíz
└── .gitignore                      # Exclusión de claves, ocultos, logs y archivos pesados
```

---

## ¿Por qué hay dos Docker (archivos Compose y contenedores)?

En este proyecto conviene distinguir entre **dos archivos Docker Compose** y los **dos contenedores** del despliegue principal:

### 1. Dos archivos Docker Compose (modos del servidor)

| Archivo | Uso | Descripción |
| :--- | :--- | :--- |
| `minecraft-tfg/docker-compose.yml` | **Versión Cross-Play** | Despliegue principal preparado para que entren clientes **Java y Bedrock** a la vez (Paper + GeyserMC/Floodgate) junto con el broker MQTT. |
| `minecraft-tfg/docker-compose-java.yml` | **Versión Solo Java** | Configuración alternativa pensada para levantar el servidor únicamente en modo Java (útil para pruebas comparativas o depuración sin la capa de Bedrock). |

*(No lances ambos archivos a la vez si comparten puertos, nombres de contenedor o la misma carpeta de datos).*

### 2. Dos contenedores en el despliegue principal

Al arrancar `minecraft-tfg/docker-compose.yml`, se levantan normalmente dos servicios:

* **`minecraft-tfg`**: el servidor de Minecraft (Paper `1.21.8` y plugins).
* **`mqtt-tfg`**: el broker MQTT (**Eclipse Mosquitto**), configurado mediante `minecraft-tfg/mosquitto.conf`, para la comunicación de eventos/telemetría.

---

## Requisitos previos

* **Git**
* **Docker** y **Docker Compose** (plugin `docker compose`)
* Los archivos del servidor (mundo, plugins como `APDMinigames`, `Geyser-Spigot`, `Floodgate`, `BedrockMapLabels`, y paquete de recursos) ubicados en la carpeta local que referencie el archivo Compose que vayas a usar.

---

## Cómo clonar el repositorio

```bash
git clone [https://github.com/salgadolopezmarina01-png/tfg-minecraft-bedrock.git](https://github.com/salgadolopezmarina01-png/tfg-minecraft-bedrock.git)
cd tfg-minecraft-bedrock
```

*(Si el repositorio está configurado como privado, necesitarás autenticarte en GitHub con un Personal Access Token o mediante SSH).*

---

## Cómo lanzar el servidor

Antes de arrancar, revisa en el archivo Compose correspondiente que las **rutas de volúmenes** apunten a tu carpeta local del servidor (por ejemplo, `../MinecraftCrossServer` si renombraste la carpeta) y confirma los **puertos expuestos**.

### Opción A: Lanzar la versión Cross-Play (principal)

```bash
cd minecraft-tfg
docker compose up -d
```

### Opción B: Lanzar la versión solo Java

```bash
cd minecraft-tfg
docker compose -f docker-compose-java.yml up -d
```

### Comprobar estado, logs y detener el servidor

```bash
# Ver contenedores activos y puertos publicados
docker compose ps

# Seguir los logs en tiempo real (pulsa Ctrl + C para salir)
docker compose logs -f

# Detener y eliminar los contenedores (añade -f docker-compose-java.yml si lanzaste solo Java)
docker compose down
```

---

## Cómo conectarse al servidor

Si el servidor está alojado en una red privada o universitaria, activa primero la **VPN** correspondiente antes de entrar.

* **Minecraft: Java Edition (`1.21.8`)**
  * Dirección: `138.100.49.23` (con el puerto TCP definido en `docker-compose.yml`; habitualmente `25565`).
* **Minecraft: Bedrock Edition (PC, iPad/tablet, móvil)**
  * Dirección: `138.100.49.23`
  * Puerto: el puerto **UDP** publicado en `docker-compose.yml` (habitualmente `19132`, o el alternativo que hayas mapeado, por ejemplo `25575`).
  * Acepta la descarga del paquete de recursos del servidor si te lo solicita al entrar.

---

## Notas y estado de pruebas

* Se añade soporte visual para etiquetas de mapa en clientes Bedrock mediante `BedrockMapLabels`.
* El archivo `docker-compose-1.21.8.yml` de la raíz se mantiene como referencia; revisa o elimina ese archivo si ya solo utilizas los de `minecraft-tfg/`.
