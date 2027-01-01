<img src="./verifart.png" width="82" alt="Verifart" align="right">

# Connectors de Verifart

Gestiona la facturació en català des del teu assistent d’IA. Pots consultar contactes i serveis, preparar pressupostos, albarans, factures i tiquets, duplicar documents, registrar compres, exportar llistats en CSV i importar l’històric del negoci.

[Web](https://verifart.cat) · [Guia del connector](https://verifart.cat/docs/mcp/) · [Format dels arxius](https://verifart.cat/docs/format-arxiu/) · [Privadesa](https://verifart.cat/privadesa/)

## Tria l’entorn

| Connector | Ús | Compte |
| --- | --- | --- |
| **Verifart Demo** | Proves amb dades fictícies | [demo.verifart.cat](https://demo.verifart.cat) |
| **Verifart Producció** | Dades reals del negoci | [app.verifart.cat](https://app.verifart.cat) |

Cada entorn té dades i autoritzacions independents. Abans de connectar-te, tria el compte de Verifart i revisa l’acord de tractament. Canviar de compte al navegador manté el connector vinculat al compte autoritzat. Si tens el connector antic que apuntava a la demo, retira’l abans d’instal·lar els nous.

## Què pots demanar

- «Quines factures emeses queden per cobrar, incloses les cobrades parcialment?»
- «Exporta en CSV els albarans d’aquest mes que encara no he enviat per correu.»
- «Prepara una còpia del pressupost amb la tarifa del client i mostra-me-la abans de desar-la.»

La skill `general` gestiona les consultes, els documents i els canvis en lot. Les factures de venda es desen com a esborranys i les compres queden registrades amb efectes fiscals. Amb el seguiment de cobraments o pagaments activat pots consultar els saldos. Per registrar moviments, aprovar factures o enviar correus, obre Verifart.

La skill `importar` permet preparar un o més ZIP, seguir la importació i reprendre-la si queda en pausa. Consulta el [format d’intercanvi](https://verifart.cat/docs/format-arxiu/) abans de migrar dades. Els moviments i estats de cobrament i pagament queden fora del ZIP.

## ChatGPT al web i Dot

1. Obre [Connectors](https://chatgpt.com/plugins) al web i tria **Afegeix → Afegeix un servidor MCP personalitzat**. Cal que el compte i l’espai de treball ho permetin.
2. Escriu **Verifart** i enganxa `https://app.verifart.cat/mcp`. Per fer proves, tria **Verifart Demo** i `https://demo.verifart.cat/mcp`.
3. Deixa **OAuth** amb la configuració automàtica. Revisa el domini i l’avís de riscos. Si hi estàs d’acord, marca **Ho entenc i vull continuar** i prem **Crea com a connector**.
4. Prem **Connecta**, comprova el compte de Verifart i tria **Només lectura** o **Autoritza la gestió**.
5. En una conversa nova, escriu `@Verifart`, selecciona el connector i demana «Consulta les unitats de mesura amb listMeasureUnits». A Dot, escriu `@Verifart` i selecciona la mateixa connexió de ChatGPT.

La instal·lació directa fa servir les eines del servidor. No cal pujar cap ZIP ni instal·lar les skills. Si a la fitxa de l’aplicació no hi ha eines o si n’afegim de noves, obre **Configuració → Connectors → Verifart → Actualitza les eines** i torna-ho a provar en una conversa nova. [Guia d’OpenAI](https://developers.openai.com/plugins/deploy/connect-chatgpt)

## Instal·lació a ChatGPT Desktop

1. Obre **Connectors → Afegeix → Afegeix un mercat web**. El nom pot variar segons la versió de l’app.
2. Escriu `verifart/plugins` a **Font**. Posa `main` a **Referència Git** i deixa **Camins parcials** buit.
3. Afegeix el marketplace. Obre **Navega pel directori**, tria **Verifart** i instal·la el connector de l’entorn que vols fer servir.
4. Comprova el domini a la pantalla d’autorització i revisa els permisos. Si el directori no s’actualitza, reinicia l’app.
5. Obre un xat nou i prova «Amb Verifart Demo, mostra’m els pressupostos pendents sense modificar cap dada».

## Codex CLI

```sh
codex plugin marketplace add verifart/plugins --ref main
codex plugin add verifart-demo@verifart
```

Per a producció, utilitza `codex plugin add verifart@verifart`. Per refrescar el catàleg, executa `codex plugin marketplace upgrade verifart`.

## Claude Code

```sh
claude plugin marketplace add verifart/plugins
claude plugin install verifart-demo@verifart
```

Per a producció, utilitza `claude plugin install verifart@verifart`.

## Altres clients MCP

Configura **Streamable HTTP** i **OAuth**. Codex i ChatGPT poden identificar-se amb CIMD. Els altres clients poden utilitzar el registre dinàmic. La connexió directa al servidor dona accés a les eines. Els paquets també inclouen les instruccions de treball general i d’importació.

- Demo — `https://demo.verifart.cat/mcp`
- Producció — `https://app.verifart.cat/mcp`

## Permisos i reconnexió

**Autoritza la gestió** permet llegir i editar contactes, serveis, pressupostos, albarans, factures i compres, i consultar els missatges de venda (`messages:read`). **Només lectura** inclou les set consultes. Els permisos depenen del teu rol al compte. Només un administrador pot autoritzar la importació massiva (`archive:import`) per separat.

Revisa els permisos que apareixen al formulari. Si amplies l’accés d’una connexió, inclou també els permisos que vulguis conservar.

Utilitza la mateixa connexió en cada conversa. El client renova l’accés fins a 30 dies. Executar `codex mcp login` inicia un altre consentiment. Les confirmacions per executar eines depenen del client.

Si abans tenies diverses connexions, comprova que la nova et funciona i revoca les antigues a **Configuració → Aplicacions autoritzades**. Amb CIMD, revocar Codex o ChatGPT tanca totes les seves sessions del compte en aquell entorn.

## Actualitzacions i ajuda

Els connectors es mantenen directament en aquest repositori. Cada client decideix quan actualitza la còpia instal·lada.

Per publicar canvis, edita [Verifart Demo](plugins/verifart-demo/) o [Verifart Producció](plugins/verifart/). Si el canvi és comú, aplica’l als dos entorns. Actualitza la versió a `plugin.json`, `.codex-plugin/plugin.json` i `.claude-plugin/plugin.json` de cada connector modificat. Executa `python3 check.py` abans de publicar.

Si tens el codi de Verifart en local, executa també `python3 check.py --docs ../verifart/docs` amb el camí al directori de documentació. Això comprova que les skills esmentin totes les operacions amb OAuth de `openapi.json` i que la guia inclosa coincideixi amb `public/format-arxiu.md`.

Per demanar ajuda, escriu a [info@verifart.cat](mailto:info@verifart.cat). Evita publicar factures, NIF, dades personals o credencials a les incidències de GitHub.
