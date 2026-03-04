#  MQTT 5 Broker

##  Descriere generală

Acest proiect implementează un **broker MQTT v5 în Python**, folosind
exclusiv modulul `socket` pentru comunicația de rețea.
Brokerul gestionează:

-   conectarea clienților
-   publicarea și distribuirea mesajelor
-   QoS 0 / 1 / 2
-   sesiuni persistente
-   Last Will
-   Keep Alive
-   interfață grafică (GUI) pentru monitorizare
-   interfață grafică (GUI) pentru monitorizare

Arhitectura este impartita in urmatoarele  module: 

-   Decoder
-   Server
-   Packet Handlers
-   Encoder
-   Transport
-   Bază de date
-   Interfață grafică

![Diagrama Arhitectura Generala](diagrams/arhitectura.jpeg)

------------------------------------------------------------------------

##  Arhitectura sistemului

### 1. Decoder

Modulul responsabil de transformarea octeților în structuri interne
Python.

-   Decodează pachetele MQTT (CONNECT, PUBLISH, SUBSCRIBE etc.)
-   Trimite structura rezultată către **Packet Handler Dispatcher**

------------------------------------------------------------------------

### 2. Packet Handlers

Modulul intermediar dintre **Decoder** și **Server**.

Dispatcher-ul rutează pachetele către handlerul corect:

-   `handle_connect()`
-   `handle_publish()`
-   `handle_subscribe()`
-   `handle_unsubscribe()`
-   `handle_disconnect()`

Fiecare handler:

-   validează pachetul
-   actualizează starea brokerului (sesiuni, topicuri, QoS, DB etc.)
-   pregătește răspunsuri (CONNACK, SUBACK, PUBACK, PUBREC, PUBCOMP, SUBACK, UNSUBACK)
-   trimite datele către Encoder si Server

------------------------------------------------------------------------

### 3. Server

Componenta care reprezintă logica principală a brokerului.
Responsabilități:

-   gestionarea sesiunilor clienților
-   gestionarea topicurilor și a mesajelor
-   distribuția mesajelor către abonați(prin intermediul Encoder -> Trasport)
-   mecanismele QoS
-   Last Will
-   verificarea keep-alive
-   integrarea cu baza de date
-   comunicarea cu GUI

------------------------------------------------------------------------

### 4. Encoder

Transformă structurile interne Python în **pachete MQTT binare**:

-   CONNACK
-   PUBACK
-   PUBLISH (QoS 0 / 1 / 2)
-   SUBACK
-	UNSUBACK
-   DISCONNECT
-	PINGREQ
-	PINGRESP
-	PUBCOMP
-	PUBREC
-	PUBREL
-	PUBREQ

------------------------------------------------------------------------

### 5. Transport

Modul dedicat **trimiterii datelor către clienți**, care gestionează:

-   scrierea în socket
-   coada de transmitere (important pentru QoS1 / QoS2)
-   detectarea clienților deconectați
-   detectarea clienților deconectați

------------------------------------------------------------------------

### 6. Database

Datele fiecarui client si sesiunile acestora vor fi stocate intr-un fisier clasic in care pastram JSON-uri

Stochează:

-   istoricul topicurilor
-   ultimele 10 mesaje per topic
-   mesaje QoS1/2 neconfirmate
-   sesiuni persistente
-   abonamente la topicuri
-   date de autentificare

------------------------------------------------------------------------

### 7. Interfață grafică (GUI)

Afișează în timp real:

-   istoricul topicurilor
-   ultimele mesaje publicate
-   lista topicurilor + abonații
-   mesajele stocate QoS1/QoS2
-   starea clienților și a sesiunilor

------------------------------------------------------------------------

##  Funcționalități Implementate

###  Autentificare

La primirea pachetului CONNECT se verifică user/parola în DB → CONNACK success / auth error. Se ia in considerare flag-ul de Clean Start.

###  Keep Alive

Dacă clientul nu transmite nimic în intervalul **KeepAlive × 1.5** →
sesiune închisă + trigger Last Will.

###  Last Will (cu Will Delay)

La deconectare anormală:

1.  se așteaptă `will_delay_interval` pentru reconectarea clientului
2.  mesajul LWT este publicat automat la sfarsitul intervalului de timp setat

###  QoS 0 / 1 / 2

Complet implementate:

-   QoS 0 → pachet trimis fara confirmare
-   QoS 1 → PUBACK - raspuns simplu de confirmare
-   QoS 2 → PUBREC(Publish received) → PUBREL(Publish release) → PUBCOMP(Publish complete)

Mesajele QoS1/2 sunt stocate până la finalizarea handshake-ului.

![Diagrama QoS](diagrams/QoS_Diagram.jpeg)

###  Flux QoS1

1.  Client → **PUBLISH(QoS1)**
2.  Handler:
    -   distribuie mesajul
    -   trimite imediat **PUBACK**

###  Flux QoS2

Handshake complet în 4 pași, gestionat secvențial:

1.  PUBLISH
2.  PUBREC
3.  PUBREL
4.  PUBCOMP

Mesajele sunt stocate până la finalul ciclului.

###  Sesiuni persistente

Persistă:

-   abonamente
-   mesaje QoS în așteptare
-   expirarea sesiunii

###  GUI funcțional

------------------------------------------------------------------------

##  Model de Execuție Multi-threaded

Modelul aplicat:

-   se creează un thread dedicat pentru fiecare client conectat
-	acel thread este responsabil pentru citirea datelor de pe socket, decodarea pachetelor, procesarea logicii (handler) și trimiterea răspunsurilor.
-   toate operațiile pentru un client sunt secvențiale și blocante pe socket-ul respectiv.
------------------------------------------------------------------------

## Bibliografie
-   https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.pdf
-   https://blog.softwaretoolbox.com/mqtt-quality-of-service-datahub
-   https://hackernoon.com/a-detailed-guide-to-the-world-of-mqtt-bo1d63cay
