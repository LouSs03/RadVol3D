# Documento de Pruebas de Caja Negra — RadVol3D

**Tipo de prueba:** Pruebas de Caja Negra

Se prueba la funcionalidad de la aplicación web RadVol3D a través de su interfaz y su API, sin conocer la implementación interna: se verifican las interfaces, la respuesta a las entradas, la integridad de los archivos, los distintos escenarios, las respuestas de la aplicación y la secuencia de mensajes. Los mensajes citados son textuales del código del sistema. Las ilustraciones (mockups de cada pantalla) están en el documento PDF que acompaña a esta prueba.


---

## Escenario 1

**Datos de Entrada:** Registro de un nuevo estudio con datos del paciente en la aplicación RadVol3D

**Entorno:** Para el registro de un nuevo estudio se tiene el formulario de alta, en el que se contempla los campos que almacenarán el código del estudio, el órgano y, de forma opcional, el nombre, el apellido y el documento (DNI) del paciente.

**Parámetros:**

- Campo Código de estudio
- Selector Órgano
- Campo Nombre del paciente
- Campo Apellido del paciente
- Campo DNI del paciente

**Respuesta de otros módulos:** Se llama al módulo de registro (alta) de estudios de la aplicación.

**Condiciones iniciales:**

1. Se puso un código de estudio válido (letras, dígitos, guion o guion bajo) y el órgano pulmón.
2. Se puso un código con espacios u otros caracteres no permitidos (por ejemplo «torax 01»).
3. Se puso nulo en los campos de nombre y apellido.
4. Se puso caracteres numéricos o símbolos en los campos de nombre y apellido (por ejemplo «Ana1», «Juan@»).
5. Se puso solo letras y espacios en nombre y apellido (por ejemplo «Ana María»).
6. Se puso un DNI con menos u más de ocho dígitos, o con letras (por ejemplo «1234567», «1234567A»).
7. Se puso un DNI de exactamente ocho dígitos.

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación permite el registro y crea el estudio. Para el caso 2, la aplicación no permite el registro y muestra un mensaje de error indicando el formato del código. Para el caso 3, la aplicación permite el registro: el nombre y el apellido son opcionales y se guardan como ausentes. Para el caso 4, la aplicación no permite el registro y muestra el mensaje «El nombre y el apellido solo admiten letras y espacios». Para el caso 5, la aplicación permite el registro. Para el caso 6, la aplicación no permite el registro y muestra un mensaje de error por DNI inválido, sin devolver el valor ingresado. Para el caso 7, la aplicación permite el registro.
- *Estado final de las variables (mensaje real del sistema):* `El nombre y el apellido solo admiten letras y espacios.` (index.html:1541, study_schema.py:55)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia y el análisis de valores límite: se insertaron distintos tipos de caracteres (letras, dígitos, símbolos, vacío) en cada campo y se contempló la respuesta de la aplicación, así como longitudes válidas e inválidas para el código y el DNI.
- *Módulos:* Para esta prueba intervienen el formulario de nuevo estudio de la interfaz, el esquema de validación de la API (StudyCreate y PatientInput), la regla de dominio de nombre de persona (is_person_name) y el repositorio de pacientes.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se ingresó al formulario de registro de un nuevo estudio, se llenaron los campos con los valores de cada condición y se presionó el botón de registrar, observando la respuesta de la aplicación (estudio creado o mensaje de error).

**Dependencias o relación con otros casos de prueba:** Se debe situar en la sección de registro de un nuevo estudio y presionar el botón de registrar una vez llenados los campos. Según la validez de los datos, se registrará el estudio o no. Es el punto de partida para los demás escenarios.


---

## Escenario 2

**Datos de Entrada:** Subida de las cuatro proyecciones de un estudio en la aplicación RadVol3D

**Entorno:** Para la carga de las proyecciones se tiene el módulo de subida, que recibe los cuatro archivos de proyección (ángulos 0, 45, 90 y 135 grados) en formato .npy para un estudio ya registrado.

**Parámetros:**

- Archivo de proyección de 0 grados
- Archivo de proyección de 45 grados
- Archivo de proyección de 90 grados
- Archivo de proyección de 135 grados

**Respuesta de otros módulos:** Se llama al módulo de subida de proyecciones del estudio.

**Condiciones iniciales:**

1. Se subieron los cuatro archivos .npy válidos.
2. Se subieron solo tres archivos, faltando uno de los ángulos.
3. Se subió como proyección un archivo que no es .npy (por ejemplo un PNG).
4. Se subió un archivo que supera el tamaño máximo permitido (1 MiB).

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación acepta las proyecciones y confirma los cuatro ángulos. Para el caso 2, la aplicación no acepta la carga y muestra un mensaje de error por falta de un archivo. Para el caso 3, la aplicación no acepta la carga y muestra un mensaje indicando que la proyección no es un .npy, nombrando el ángulo afectado. Para el caso 4, la aplicación no acepta la carga y muestra un mensaje de archivo demasiado grande, nombrando el ángulo y el límite.
- *Estado final de las variables (mensaje real del sistema):* La casilla de la proyección rechazada se marca con `Rechazada por el servidor` (index.html:1742).

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia: se probaron archivos válidos, archivos faltantes, archivos de formato incorrecto y archivos que exceden el tamaño permitido, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen el módulo de subida de proyecciones de la interfaz, el router de proyecciones de la API y el cargador de proyecciones del servicio.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se ingresó al estudio registrado, se seleccionaron los archivos de proyección según cada condición y se presionó el botón de subir, observando la respuesta de la aplicación.

**Dependencias o relación con otros casos de prueba:** Depende del escenario 1: el estudio debe existir previamente. Se debe situar en la sección de subida de proyecciones del estudio.


---

## Escenario 3

**Datos de Entrada:** Subida de una radiografía (DICOM) para un estudio de una sola imagen en RadVol3D

**Entorno:** Para el modo de una radiografía se tiene el módulo de subida de un archivo DICOM, que se almacena para un estudio registrado en ese modo de entrada.

**Parámetros:**

- Archivo DICOM de la radiografía

**Respuesta de otros módulos:** Se llama al módulo de subida de la radiografía del estudio.

**Condiciones iniciales:**

1. Se subió un archivo DICOM válido.
2. Se subió un archivo que no es DICOM (por ejemplo un PDF).
3. Se subió un archivo DICOM que supera el tamaño máximo permitido.

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación acepta la radiografía y confirma su tamaño. Para el caso 2, la aplicación no acepta el archivo y muestra el mensaje «El archivo no es un DICOM». Para el caso 3, la aplicación no acepta el archivo y muestra un mensaje de tamaño máximo excedido.
- *Estado final de las variables (mensaje real del sistema):* `No es un DICOM: usa un archivo .dcm, .dicom o sin extensión.` (index.html:1588)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia: se probó un archivo válido, un archivo de tipo incorrecto y un archivo de tamaño excesivo, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen el módulo de subida de radiografía de la interfaz y el router de radiografía de la API.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se ingresó al estudio en modo de una radiografía, se seleccionó el archivo según cada condición y se presionó el botón de subir, observando la respuesta de la aplicación.

**Dependencias o relación con otros casos de prueba:** Depende de la existencia de un estudio creado en modo de una radiografía (escenario 1 con modo de entrada radiografía).


---

## Escenario 4

**Datos de Entrada:** Procesamiento de un estudio en la aplicación RadVol3D

**Entorno:** Para iniciar el procesamiento (reconstrucción 3D y segmentación) se tiene el botón de procesar del estudio, que lanza el flujo de procesamiento en segundo plano.

**Parámetros:**

- Botón Procesar estudio

**Respuesta de otros módulos:** Se llama al módulo de procesamiento del estudio.

**Condiciones iniciales:**

1. Se presionó procesar sobre un estudio que ya tiene sus cuatro proyecciones y está pendiente.
2. Se presionó procesar sobre un estudio al que le faltan proyecciones.
3. Se presionó procesar sobre un estudio que ya está en procesamiento o ya terminó.

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación acepta la solicitud, inicia el procesamiento y entrega la dirección para consultar el estado. Para el caso 2, la aplicación no inicia el procesamiento y muestra un mensaje de conflicto indicando que faltan proyecciones. Para el caso 3, la aplicación no inicia un nuevo procesamiento y muestra un mensaje de conflicto por el estado del estudio.
- *Estado final de las variables (mensaje real del sistema):* `El estudio RV-0418 se está procesando. El visor se habilita cuando termina.` (index.html:2065)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia sobre el estado del estudio: listo, incompleto y ya procesado, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen el botón de procesar de la interfaz, el router de estudios de la API y el servicio de estudios que coordina el procesamiento.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se ingresó al estudio, se presionó el botón de procesar según cada condición y se observó la respuesta de la aplicación y el estado resultante.

**Dependencias o relación con otros casos de prueba:** Depende de los escenarios 1 y 2: el estudio debe existir y, para el caso exitoso, tener sus cuatro proyecciones cargadas.


---

## Escenario 5

**Datos de Entrada:** Consulta del historial y búsqueda de estudios por DNI en la aplicación RadVol3D

**Entorno:** Para la consulta del historial se tiene el módulo de historial, que lista los estudios y permite buscarlos por el documento (DNI) del paciente.

**Parámetros:**

- Campo DNI de búsqueda
- Controles de paginación

**Respuesta de otros módulos:** Se llama al módulo de historial y búsqueda de estudios.

**Condiciones iniciales:**

1. Se consultó el historial sin ningún filtro.
2. Se buscó por un DNI de ocho dígitos existente.
3. Se buscó por un DNI de ocho dígitos sin estudios asociados.
4. Se buscó por un DNI inválido (menos de ocho dígitos o con letras).

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación muestra la lista de estudios paginada. Para el caso 2, la aplicación muestra los estudios de ese DNI. Para el caso 3, la aplicación muestra una lista vacía. Para el caso 4, la aplicación no realiza la búsqueda y muestra un mensaje de error, sin devolver el DNI ingresado.
- *Estado final de las variables (mensaje real del sistema):* `El DNI debe tener exactamente 8 dígitos.` (index.html:1546, 2871)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia y el análisis de valores límite sobre el DNI y la paginación, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen el módulo de historial de la interfaz, el router de historial de la API y el esquema de búsqueda.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se ingresó a la sección de historial, se ingresó el DNI según cada condición y se observó la respuesta de la aplicación.

**Dependencias o relación con otros casos de prueba:** Para ver resultados concretos conviene haber registrado antes estudios (escenario 1); el historial vacío también es una respuesta válida.


---

## Escenario 6

**Datos de Entrada:** Consulta del resultado y descarga de archivos de un estudio en RadVol3D

**Entorno:** Para la consulta del resultado se tiene el módulo de resultado, que muestra las lesiones detectadas y permite descargar el volumen y las mallas 3D de un estudio terminado.

**Parámetros:**

- Vista de resultado del estudio
- Enlaces de descarga (volumen y mallas)

**Respuesta de otros módulos:** Se llama al módulo de resultado y descargas del estudio.

**Condiciones iniciales:**

1. Se consultó el resultado de un estudio que ya terminó su procesamiento.
2. Se consultó el resultado de un estudio que aún no ha terminado.
3. Se descargó una malla o el volumen de un estudio terminado.
4. Se descargó la malla de una lesión con un número inexistente.

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación muestra el resultado con la lista de lesiones y las direcciones de descarga. Para el caso 2, la aplicación no muestra el resultado y presenta un mensaje de conflicto indicando que el resultado solo existe cuando el estudio termina. Para el caso 3, la aplicación entrega el archivo solicitado. Para el caso 4, la aplicación responde que el archivo no se encuentra.
- *Estado final de las variables (mensaje real del sistema):* `2 lesiones · … Las lesiones detectadas aparecen en rojo.` (index.html:2113, 2014)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia sobre el estado del estudio y la existencia de los archivos solicitados, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen la vista de resultado de la interfaz y el router de resultado y descargas de la API.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se ingresó al resultado del estudio según cada condición y se observó la respuesta de la aplicación y la descarga de archivos.

**Dependencias o relación con otros casos de prueba:** Depende del escenario 4: el estudio debe haber sido procesado para tener un resultado disponible.


---

## Escenario 7

**Datos de Entrada:** Eliminación de un estudio en la aplicación RadVol3D

**Entorno:** Para la eliminación se tiene la acción de borrar un estudio, que lo elimina junto con sus archivos asociados.

**Parámetros:**

- Acción Eliminar estudio

**Respuesta de otros módulos:** Se llama al módulo de eliminación de estudios.

**Condiciones iniciales:**

1. Se eliminó un estudio existente que no está en procesamiento.
2. Se intentó eliminar un estudio que se está procesando.
3. Se intentó eliminar un estudio que no existe.

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación elimina el estudio y confirma la operación sin contenido adicional. Para el caso 2, la aplicación no elimina el estudio y muestra un mensaje de conflicto indicando que se está procesando. Para el caso 3, la aplicación responde que el estudio no se encuentra.
- *Estado final de las variables (mensaje real del sistema):* `¿Eliminar el estudio RV-0355 con todos sus archivos? No se puede deshacer.` (index.html:2559) y, si está en proceso, `El estudio 'RV-0355' se esta procesando y no se puede borrar.` (study_metadata_store.py:321)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia sobre el estado y la existencia del estudio, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen la acción de eliminar de la interfaz y el router de estudios de la API.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se seleccionó un estudio y se ejecutó la acción de eliminar según cada condición, observando la respuesta de la aplicación.

**Dependencias o relación con otros casos de prueba:** Depende del escenario 1 para tener estudios que eliminar; se relaciona con el escenario 4 cuando el estudio está en procesamiento.


---

## Escenario 8

**Datos de Entrada:** Visualización del modelo 3D de un estudio en el visor de RadVol3D

**Entorno:** Para la visualización se tiene el visor 3D, que carga el modelo del órgano y de los tumores de un estudio a partir de su código en la dirección.

**Parámetros:**

- Dirección del visor con el código del estudio

**Respuesta de otros módulos:** Se llama al módulo del visor 3D del estudio.

**Condiciones iniciales:**

1. Se abrió el visor de un estudio existente y terminado.
2. Se abrió el visor de un estudio con un código que no existe.
3. Se abrió el visor con un código de formato inválido (con espacio).

**Datos de Salida:**

- *Resultados entregados:* Para el caso 1, la aplicación muestra la página del visor y carga el modelo 3D. Para el caso 2, la aplicación muestra la misma página del visor con el aviso de estudio no encontrado. Para el caso 3, la aplicación responde que la petición es incorrecta.
- *Estado final de las variables (mensaje real del sistema):* `Arrastra para rotar, rueda para acercar. Las lesiones detectadas aparecen en rojo.` (index.html:2014)

**Requisitos de configuración para hacer la prueba:**

- *Método de Prueba:* Se usó la partición de equivalencia sobre la existencia y el formato del código del estudio, observando la respuesta de la aplicación.
- *Módulos:* Para esta prueba intervienen la página del visor de la interfaz y el router del visor de la API.
- *Hardware y Software:* Computadora con el navegador Google Chrome y conexión a internet. El sistema se ejecuta como aplicación web: un servidor FastAPI sobre uvicorn (Python 3.11) y una base de datos PostgreSQL alojada en Supabase. La prueba puede realizarse sobre el despliegue en https://radvol3d.me o sobre el servidor local en http://127.0.0.1:8000.
- *Procedimientos o herramientas:* Para la ejecución de esta prueba se abrió la dirección del visor con el código del estudio según cada condición y se observó la respuesta de la aplicación.

**Dependencias o relación con otros casos de prueba:** Depende del escenario 4: para ver el modelo cargado, el estudio debe haber sido procesado.

