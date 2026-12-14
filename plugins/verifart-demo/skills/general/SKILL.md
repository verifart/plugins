---
name: general
description: Consulta, crea o edita contactes, serveis, pressupostos, albarans, factures i compres de Verifart amb el connector MCP. Diagnostica permisos i autoritzacions repetides. Inclou les altes individuals i les correccions de registres existents, fins i tot en lot.
---

Entorn: Verifart Demo (https://demo.verifart.cat). Utilitza només el servidor verifart-demo per a aquest entorn.

# Treballar amb Verifart

Utilitza les eines del connector Verifart que ofereix el client. Comprova l’entorn abans d’escriure si hi ha més d’una connexió o l’usuari ha especificat demo o producció. La demo és a `demo.verifart.cat` i producció a `app.verifart.cat`. Si l’entorn és ambigu, resol-ho amb l’usuari.

## Connexió i permisos

- Cerca les eines de Verifart al catàleg del client, incloses les que es carreguen sota demanda. Si només apareixen els skills, comprova que el servidor MCP estigui habilitat i connectat. Explica què falta abans de proposar alternatives. Evita crear un client OAuth temporal per a cada conversa.
- Que una eina aparegui al catàleg no garanteix el permís per executar-la. El plugin demana inicialment lectura dels sis recursos. Les connexions anteriors poden tenir menys permisos. Si reps `insufficient_scope`, utilitza el flux del connector per afegir els permisos necessaris per a la tasca. Per revisar i corregir compres calen `purchases:read` i `purchases:write`. En ampliar permisos, conserva els que encara calguin. El nou consentiment per al mateix client i compte substitueix l’anterior.
- Si l’accés ha caducat, deixa que el client renovi la sessió. Si la renovació retorna `invalid_grant`, inicia una nova autorització des del connector. Un error 403 també pot indicar una funcionalitat desactivada o un origen incorrecte. Llegeix el detall abans de tornar a demanar accés.
- Si l’usuari ha d’autoritzar sovint, comprova si el client reutilitza el registre OAuth i conserva la sessió entre execucions. Verifart dona tokens d’accés de fins a una hora i concessions de fins a 30 dies. El client ha de serialitzar les renovacions i desar de manera segura la nova parella de tokens. Reutilitzar un token de renovació consumit revoca la concessió. Evita demanar o mostrar credencials al xat.

## Consultes i canvis

Consulta l’esquema de l’eina per als arguments. Per exemple, per revisar les compres d’un trimestre, crida `listPurchases` amb `{"query":{"from":"2025-04-01","to":"2025-06-30","page":1}}`. Recorre les pàgines fins a cobrir `page.totalItems`. Per recuperar els detalls usa `getPurchase` amb `path.id` o `selectPurchases` amb fins a 50 identificadors a `query.id`.

Abans d’editar, llegeix el registre vigent. Envia els camps editables que cal conservar i la `revision` quan correspongui. Respecta `fiscalDataLocked`. Si reps un 409, torna a llegir el registre i comprova el conflicte abans de continuar. Si una creació queda sense resposta, reutilitza la mateixa `idempotencyKey` i el mateix contingut quan l’eina ho permeti. Altrament comprova si ja s’ha creat abans de repetir-la.

Verifica el resultat amb una nova lectura. En lots, distingeix els canvis comprovats, els registres sense canvis i les incidències. En una conciliació, identifica quines xifres provenen dels justificants i quines de les declaracions presentades. Explicita les diferències que quedin.

## Documentació de Verifart

- [Connector MCP, instal·lació i exemples](https://verifart.cat/docs/mcp/)
- [OAuth, permisos i formats de dades](https://verifart.cat/docs/api/)
- [Operacions i esquemes de l’API pública](https://verifart.cat/docs/referencia-api/)
