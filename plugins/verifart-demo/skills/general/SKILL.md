---
name: general
description: Consulta, crea o edita contactes, serveis, pressupostos, albarans, factures, tiquets i compres de Verifart amb MCP. Inclou duplicació de documents, preus, missatges de venda, saldos pendents, exportació en CSV, descàrrega de PDF, canvis en lot i problemes d’accés.
---

Entorn: Verifart Demo (https://demo.verifart.cat). Utilitza només el servidor verifart-demo per a aquest entorn.

# Treballar amb Verifart

Comprova l’entorn i el compte abans d’accedir a les dades. Si hi ha dubtes, resol-los amb l’usuari. La demo és a `demo.verifart.cat` i producció a `app.verifart.cat`. El compte queda fixat en autoritzar la connexió encara que l’usuari canviï de compte al navegador. Reserva la skill `importar` per a importacions massives amb ZIP.

## Connexió i permisos

- Reutilitza la connexió MCP instal·lada, també en obrir un xat nou. Si ja tens els permisos necessaris, continua sense demanar una altra autorització. Cerca les eines al catàleg del client, incloses les que es carreguen sota demanda. Si només apareixen les skills, comprova que el servidor estigui habilitat i connectat. No creïs clients OAuth temporals ni executis `codex mcp login` per comprovar la sessió.
- A la primera connexió, fes servir el flux OAuth del connector i respecta la selecció de l’usuari. **Autoritza la gestió** agrupa en un sol pas `:read` i `:write` per a `contacts`, `services`, `quotes`, `delivery-notes`, `invoices` i `purchases`, més `messages:read`. **Només lectura** inclou les set consultes. El rol Lectura permet consultes, Edició hi afegeix escriptures i Administració permet autoritzar també `archive:import` per separat.
- Si reps `insufficient_scope` i falta el permís, explica quina operació el requereix. Amplia la mateixa connexió una sola vegada amb els permisos indicats pel servidor i els que cal conservar. L’ampliació substitueix la selecció anterior. Si l’usuari ho denega, el permís ja hi consta o l’error es repeteix, atura els intents. Revisa l’entorn, el compte, el rol i la sessió del client.
- Deixa que el client renovi l’accés automàticament. El token dura fins a una hora i la concessió fins a 30 dies. Amb `invalid_grant`, torna a connectar una vegada des del mateix connector. No demanis ni mostris credencials. Un origen incorrecte, una funcionalitat desactivada o una confirmació d’execució del client no es resolen amb un altre consentiment OAuth.

## Consultes i fitxers

Utilitza les eines que anunciï el servidor i consulta’n l’esquema abans de passar arguments. Per a un registre concret, envia l’identificador a `path.id`.

| Recurs | Consulta | Canvis |
| --- | --- | --- |
| Contactes | `listContacts`, `getContact` | `createContact`, `updateContact` |
| Serveis | `listServices`, `getService` | `createService`, `updateService`, `updateServicePrices`, `deleteService` |
| Unitats | `listMeasureUnits` | `createMeasureUnit` |
| Missatges de venda | `listDocumentMessages` | Des de Verifart |
| Pressupostos | `listQuotes`, `getQuote`, `downloadQuotePdf`, `exportQuotesCsv`, `prepareQuoteDuplicate` | `createQuote`, `updateQuote` |
| Albarans | `listDeliveryNotes`, `getDeliveryNote`, `downloadDeliveryNotePdf`, `exportDeliveryNotesCsv`, `prepareDeliveryNoteDuplicate` | `createDeliveryNote`, `updateDeliveryNote` |
| Factures i tiquets | `listInvoices`, `getInvoice`, `selectInvoices`, `downloadInvoicePdf`, `exportInvoicesCsv`, `prepareInvoiceDuplicate` | `createInvoice`, `updateInvoice`, `discardInvoice` |
| Compres | `listPurchases`, `getPurchase`, `selectPurchases`, `exportPurchasesCsv`, `preparePurchaseDuplicate` | `createPurchase`, `updatePurchase` |

- Filtra els documents amb `query.contactId` per evitar confondre contactes amb el mateix nom. Les dates `from` i `to` són inclusives. En compres filtren per data d’expedició. Incrementa `query.page` fins a cobrir `page.totalItems`. En factures i compres, `summary.totals` cobreix tot el filtre. Per recuperar fins a 50 detalls alhora, passa una llista a `query.id` a l’eina de selecció.
- Per consultar totes les factures emeses amb saldo pendent, crida `listInvoices` amb `{"query":{"status":"issued","paymentStatus":["outstanding","partial"]}}`. El filtre de saldo requereix el seguiment activat i també s’aplica a albarans i compres. Llegeix `payment.paidCents` i `payment.outstandingCents` en cèntims. Si falta `payment`, no pressuposis que el saldo és zero. En factures i compres, `summary.outstandingCents` dona el saldo del filtre quan està disponible. Els moviments es consulten i es registren a Verifart.
- En vendes, `tag` exigeix totes les etiquetes indicades. Per trobar factures emeses que es poden enviar per primer cop o tenen una incidència de correu, usa `{"query":{"status":"issued","mailStatus":["unsent","issue"]}}`. Distingeix el correu de la tramesa fiscal (`dispatchStatus`).
- Per exportar un CSV, envia els filtres del llistat sense `page`. Una crida inclou totes les pàgines. Tant per a CSV com per a PDF, descodifica `content[0].resource.blob` de base64 i desa els bytes originals. Conserva el BOM del CSV UTF-8. La descàrrega de factures requereix que estiguin emeses.

## Crear, duplicar i editar

Llegeix el registre vigent abans d’editar-lo. Envia a `body` els camps editables que cal conservar i la `revision` quan correspongui. Per descartar un esborrany o retirar un servei, passa la revisió a `query.revision`. Davant d’un 409, torna a llegir i revisa el conflicte. Si una creació queda sense resposta, reutilitza la mateixa `idempotencyKey` i el mateix contingut quan l’eina ho permeti. Altrament comprova si ja s’ha creat abans de repetir-la.

- **Duplicació.** Prepara la còpia amb l’eina de lectura corresponent. La còpia porta la data d’avui i conserva les línies i opcions reutilitzables, sense adjunts ni vincles de conversió. Mostra-la per revisar-la. Quan l’usuari ho confirmi, envia la còpia revisada a `body` de l’eina de creació, amb una clau nova si fas servir idempotència. En compres cal el nou número del proveïdor.
- **Vendes.** `createInvoice` prepara un esborrany. Per a un tiquet indica `invoiceKind: "ticket"`, `operation: "domestic"` i `withholding: 0`. Mantén el tipus i, si escau, `contactId` i `ticketCategory` en editar-lo. L’aprovació, l’anul·lació, les conversions entre documents, els adjunts i l’enviament de correus es gestionen a Verifart.
- **Compres.** `createPurchase` registra la compra amb efectes fiscals. Revisa el proveïdor, el número del justificant (`number`), la data d’expedició (`date`), la d’operació (`operationDate`), la de recepció (`receivedDate`) i els imports. Verifart assigna `receiptNumber`. Respecta `fiscalDataLocked` en editar.
- **Preus i unitats.** Consulta les etiquetes del contacte. Si n’hi ha una amb `priceList: true`, busca el preu corresponent a `prices` del servei. Si el servei no té cap preu per a aquesta tarifa o el contacte no té tarifa, aplica el preu per defecte. Envia `unitPrice` com a cadena decimal en euros nets. Copia la unitat a `unit`. Per crear-ne una de pròpia, consulta primer les existents, envia el singular a `body.name` i reutilitza el `name` retornat. Si reps `pluralPending: true`, avisa que s’utilitzarà el singular. Per editar preus en lot envia fins a 1.000 serveis amb `id` i `revision` a `body.changes`.
- **Descomptes.** `discountRate` a l’etiqueta és una proposta. Aplica el descompte explícitament a cada línia afectada amb `"discount":{"scope":"line","rate":20}` o a totes les línies amb `scope: "document"` i el mateix percentatge. Omet `totalCents` perquè el servidor el recalculi.
- **Missatges.** El catàleg pot contenir dades bancàries. En factures ordinàries, albarans i pressupostos, ometre `body.messages` aplica les regles automàtiques en crear i conserva les còpies en editar. Una llista ordenada substitueix les còpies i `[]` les retira. Copia `id`, `type`, `label` i `detail` dels missatges desats i deixa `automatic` al catàleg. Si coincideixen diverses formes de pagament, demana quina cal conservar i envia la llista completa amb una sola forma de pagament. Omet els missatges en tiquets i compres.

Verifica el resultat amb una nova lectura. En lots, distingeix els canvis comprovats, els registres sense canvis i les incidències. En una conciliació, identifica quines xifres provenen dels justificants i quines de les declaracions presentades. Explicita les diferències que quedin.

## Documentació de Verifart

- [Connector MCP, instal·lació i exemples](https://verifart.cat/docs/mcp/)
- [OAuth, permisos i formats de dades](https://verifart.cat/docs/api/)
- [Operacions i esquemes de l’API pública](https://verifart.cat/docs/referencia-api/)
