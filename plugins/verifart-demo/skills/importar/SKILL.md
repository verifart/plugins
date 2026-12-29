---
name: importar
description: Utilitza aquesta skill exclusivament per preparar, executar, consultar o reprendre una importació massiva de dades a Verifart mitjançant ZIP.
---

Entorn: Verifart Demo (https://demo.verifart.cat). Utilitza només el servidor verifart-demo per a aquest entorn.

Per registrar una factura individual, modificar registres en lot o exportar un llistat en CSV, fes servir la skill `general`. Si ja tens l’identificador d’una importació, ves directament a [Consultar el progrés](#consultar-el-progrés).

## Preparar els fitxers

Llegeix el [format d’intercanvi](references/format-arxiu.md) per obtenir les capçaleres exactes, relacions i regles de cada CSV. Identifica els fitxers d’origen i les dades que vol migrar l’usuari. Per importar factures, comprova el NIF del titular. Comprova que els números de document i els NIF conserven els zeros inicials. Si falten originals de venda o dades fiscals necessàries, indica quins registres afecten i resol-ho amb l’usuari.

Posa `manifest.json` de versió 1 a l’arrel de cada ZIP. Per importar només l’agenda n’hi ha prou amb el manifest i `contactes.csv`. Conserva el PDF original de cada venda, relaciona cada línia i adjunt amb el seu document, calcula els SHA-256 dels fitxers i quadra els totals amb els de l’origen. Els moviments i estats de cobrament i pagament queden fora del ZIP.

Comprova els límits de la guia, inclosos els 90 MiB de ZIP, 512 MiB de contingut descomprimit i 8.192 entrades. Si cal dividir l’històric, mantén cada factura amb les seves línies, vincles i fitxers. Posa primer el perfil i els contactes. Respecta l’ordre de recepció de les compres i situa les originals abans de les rectificatives. Si l’encàrrec només és preparar els fitxers, lliura els ZIP amb l’ordre d’importació.

## Autoritzar i pujar cada ZIP

Abans de pujar factures, comprova amb l’usuari a **Configuració** del compte de destinació que les dades de facturació i de l’activitat fiscal siguin completes i que el NIF coincideixi amb el titular de l’històric. Si el paquet inclou un perfil complet per recuperar un compte buit, fes la mateixa comprovació amb `perfil.csv`. Si falten dades o els NIF difereixen, resol-ho amb l’usuari abans de pujar les factures.

Revisa amb l’usuari l’entorn, el compte de destinació, els recomptes i les incidències. Si trasllades dades de demo a producció, comprova que no hi hagi factures de prova. Només el rol Administració pot autoritzar `archive:import`. Reutilitza la connexió MCP del compte. Si falta el permís, demana’l una sola vegada amb els permisos que cal conservar. Si es denega o torna a faltar, atura els intents i comprova la connexió.

Quan l’usuari autoritzi la importació, crida `importArchive` amb el SHA-256 del ZIP acabat a `sha256` en hexadecimal minúscul. Comprova que `url` coincideixi exactament amb l’origen HTTPS d’aquest entorn seguit de `/mcp/upload`, que `method` sigui `POST` i que `contentType` sigui `application/zip`. Envia els bytes exactes amb la capçalera `authorization` retornada. La credencial és d’un sol ús i caduca en deu minuts com a màxim. Evita redireccions i mantén-la fora dels informes.

Amb terminal, utilitza els valors de la resposta a les variables corresponents.

```sh
curl --silent --show-error --fail-with-body --request POST \
  --header "Authorization: $UPLOAD_AUTHORIZATION" \
  --header "Content-Type: $UPLOAD_CONTENT_TYPE" \
  --data-binary "@$ZIP_PATH" "$UPLOAD_URL"
```

Si no pots enviar fitxers per HTTPS, lliura el mateix ZIP per importar-lo a **Configuració → Importació i còpies**.

## Consultar el progrés

La resposta HTTP 202 de la pujada conté l’`id` de la feina. Conserva’l i crida `getArchiveImport` amb `{"path":{"id":"…"}}` des de la mateixa connexió. No registris un altre client OAuth ni tornis a iniciar sessió per consultar el progrés.

- Amb `queued` o `running`, consulta periòdicament `processed` i `total` fins que acabi.
- Amb `paused`, revisa `error` i reprèn la feina autoritzada amb `resumeArchiveImport` i el mateix `path.id`. Continua consultant la feina sense tornar a pujar el ZIP.
- Amb `failed`, comunica l’error i els registres ja confirmats. Revisa la causa abans de preparar una altra pujada.
- Amb `completed`, comunica els registres incorporats (`imported`), els idèntics (`identical`) i els conflictes omesos (`conflicts`). Revisa el resultat abans de pujar el ZIP següent. Després d’importar factures, recorda a l’usuari que revisi **Configuració → Numeració** abans d’emetre.
