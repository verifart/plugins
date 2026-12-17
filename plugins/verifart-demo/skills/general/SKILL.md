---
name: general
description: Consulta, crea o edita contactes, serveis, pressupostos, albarans, factures i compres de Verifart amb el connector MCP. Diagnostica permisos i autoritzacions repetides. Inclou les altes individuals i les correccions de registres existents, fins i tot en lot.
---

Entorn: Verifart Demo (https://demo.verifart.cat). Utilitza només el servidor verifart-demo per a aquest entorn.

# Treballar amb Verifart

Utilitza les eines del connector Verifart que ofereix el client. Comprova l’entorn abans d’escriure si hi ha més d’una connexió o l’usuari ha especificat demo o producció. La demo és a `demo.verifart.cat` i producció a `app.verifart.cat`. Si l’entorn és ambigu, resol-ho amb l’usuari.

## Connexió i permisos

- Reutilitza la connexió MCP instal·lada per a aquest entorn i compte, també en obrir un xat nou. Cerca les eines al catàleg, incloses les que es carreguen sota demanda. Si només apareixen les skills, comprova que el servidor estigui habilitat i connectat. No creïs clients OAuth temporals ni executis `codex mcp login` per comprovar la sessió.
- Fes servir el flux OAuth del connector. En la primera connexió proposa **Gestió** en una sola autorització, amb `:read` i `:write` per a cadascun dels sis recursos (`contacts`, `services`, `quotes`, `delivery-notes`, `invoices` i `purchases`). Respecta **Només lectura** o qualsevol selecció més limitada de l’usuari. Si la connexió ja permet la tasca, utilitza-la directament. Reserva `archive:import` per a la skill `importar`.
- Davant d’un `insufficient_scope`, comprova si el permís ja consta com a concedit. Si ja hi consta, diagnostica la connexió sense tornar-lo a demanar. Si falta, agrupa els permisos que indica el servidor i els ja concedits en una sola ampliació de la mateixa connexió. Per escriure, proposa Gestió. Si l’usuari ha triat només lectura, explica quina operació requereix ampliar-la abans de continuar. Si denega l’ampliació o es repeteix el mateix error, atura els intents d’autorització. Comprova l’entorn, el compte, la connexió que utilitza el xat i si el client conserva la sessió. No repeteixis una escriptura amb resultat incert.
- Deixa que el client renovi l’accés automàticament. El token dura fins a una hora i la concessió fins a 30 dies. Si la renovació retorna `invalid_grant`, torna a connectar una vegada des del mateix connector. No demanis ni mostris credencials. Un 403 per origen incorrecte o funcionalitat desactivada i una confirmació d’execució del client no es resolen amb un altre consentiment OAuth.

## Consultes i canvis

Consulta l’esquema de l’eina per als arguments. Per exemple, per revisar les compres d’un trimestre, crida `listPurchases` amb `{"query":{"from":"2025-04-01","to":"2025-06-30","page":1}}`. Recorre les pàgines fins a cobrir `page.totalItems`. Per recuperar els detalls usa `getPurchase` amb `path.id` o `selectPurchases` amb fins a 50 identificadors a `query.id`.

Abans d’editar, llegeix el registre vigent. Envia els camps editables que cal conservar i la `revision` quan correspongui. Respecta `fiscalDataLocked`. Si reps un 409, torna a llegir el registre i comprova el conflicte abans de continuar. Si una creació queda sense resposta, reutilitza la mateixa `idempotencyKey` i el mateix contingut quan l’eina ho permeti. Altrament comprova si ja s’ha creat abans de repetir-la.

Verifica el resultat amb una nova lectura. En lots, distingeix els canvis comprovats, els registres sense canvis i les incidències. En una conciliació, identifica quines xifres provenen dels justificants i quines de les declaracions presentades. Explicita les diferències que quedin.

## Documentació de Verifart

- [Connector MCP, instal·lació i exemples](https://verifart.cat/docs/mcp/)
- [OAuth, permisos i formats de dades](https://verifart.cat/docs/api/)
- [Operacions i esquemes de l’API pública](https://verifart.cat/docs/referencia-api/)
