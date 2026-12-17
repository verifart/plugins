---
name: importar
description: Utilitza aquesta skill exclusivament per preparar o executar una importació massiva de dades a Verifart mitjançant un ZIP.
---

Entorn: Verifart Demo (https://demo.verifart.cat). Utilitza només el servidor verifart-demo per a aquest entorn.

Per registrar una factura individual o modificar registres que ja són a Verifart, encara que en siguin molts, fes servir la skill `general`. Reserva `importar` per incorporar dades en massa, com ara un històric de facturació o una agenda de contactes.

Llegeix el [format d’intercanvi](references/format-arxiu.md) per obtenir les capçaleres exactes, relacions i regles de cada CSV. Identifica els fitxers d’origen i les dades que vol migrar l’usuari. Per importar factures, comprova el NIF del titular. Comprova que els números de document i els NIF conserven els zeros inicials. Si falten originals de venda o dades fiscals necessàries, indica quins registres afecten i resol-ho amb l’usuari.

Prepara un únic ZIP amb el manifest a l’arrel i les taules que corresponguin. Conserva l’original PDF de cada venda, relaciona cada línia i adjunt amb el seu document, calcula els SHA-256 dels fitxers i quadra els totals amb els de l’origen. Per a una migració només de contactes n’hi ha prou amb el manifest i `contactes.csv`. Si l’encàrrec és preparar el paquet, lliura el ZIP.

Abans de pujar factures, comprova a **Configuració** del compte de destinació que les dades de facturació i de l’activitat fiscal siguin completes i que el NIF coincideixi amb el titular de l’històric. Si el paquet inclou un perfil complet per recuperar un compte buit, fes la mateixa comprovació amb `perfil.csv`. Si falten dades o els NIF difereixen, resol-ho amb l’usuari abans de pujar les factures.

Per importar, revisa amb l’usuari el compte de destinació, els recomptes i les incidències. Quan autoritzi la importació, calcula el SHA-256 del ZIP acabat i invoca `importArchive` amb `sha256`. Reutilitza la connexió MCP d’aquest entorn. Si falta `archive:import`, demana’l una sola vegada des del connector, juntament amb els permisos que ja té la connexió. Si es denega o torna a faltar, atura els intents i comprova la connexió. No registris un altre client OAuth ni tornis a iniciar sessió per consultar el progrés.

Envia els bytes exactes al servei de Verifart indicat a la resposta de l’eina, amb el mètode, el tipus de contingut i la capçalera d’autorització que retorna. Per exemple, en un entorn amb terminal, amb els valors de la resposta a les variables corresponents:

```sh
curl --silent --show-error --fail-with-body --request POST \
  --header "Authorization: $UPLOAD_AUTHORIZATION" \
  --header "Content-Type: $UPLOAD_CONTENT_TYPE" \
  --data-binary "@$ZIP_PATH" "$UPLOAD_URL"
```

La credencial de pujada és d’un sol ús. Mantén-la fora dels informes i evita les redireccions. La pujada retorna l’identificador de la importació. Consulta `getArchiveImport` amb l’identificador a `path.id` fins que acabi i comunica quants registres s’han incorporat, quants eren idèntics i quins conflictes s’han omès. Si falla la validació, revisa el detall abans de preparar una altra pujada. Si l’entorn de l’agent no pot enviar fitxers per HTTPS, lliura el mateix ZIP per importar-lo a **Configuració → Importació i còpies**.
