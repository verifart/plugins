<img src="./verifart.png" width="82" alt="Verifart" align="right">

# Connectors de Verifart

Gestiona la facturació en català des del teu assistent d’IA. Pots consultar contactes i factures, preparar pressupostos i albarans, registrar compres i importar l’històric del negoci.

[Web](https://verifart.cat) · [Guia del connector](https://verifart.cat/docs/mcp/) · [Format dels arxius](https://verifart.cat/docs/format-arxiu/) · [Privadesa](https://verifart.cat/privadesa/)

## Tria l’entorn

| Connector | Ús | Compte |
| --- | --- | --- |
| **Verifart Demo** | Proves amb dades fictícies | [demo.verifart.cat](https://demo.verifart.cat) |
| **Verifart Producció** | Dades reals del negoci | [app.verifart.cat](https://app.verifart.cat) |

Cada entorn té dades i autoritzacions independents. Abans de connectar-te, entra al compte de Verifart corresponent i revisa l’acord de tractament. Si tens el connector antic que apuntava a la demo, retira’l abans d’instal·lar els nous.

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

Amb **Autoritza la gestió** concedeixes de cop la lectura i l’escriptura de tots sis recursos. També pots triar **Només lectura**. La importació massiva requereix un permís addicional. Si el client ja especifica una selecció concreta, revisa els permisos que apareixen al formulari.

Utilitza la mateixa connexió en cada conversa. El client renova l’accés fins a 30 dies. Executar `codex mcp login` inicia un altre consentiment. Les confirmacions per executar eines depenen del client.

Si abans tenies diverses connexions, comprova que la nova et funciona i revoca les antigues a **Configuració → Aplicacions autoritzades**. Amb CIMD, revocar Codex o ChatGPT tanca totes les seves sessions del compte en aquell entorn.

## Actualitzacions i ajuda

Els connectors es mantenen directament en aquest repositori. Cada client decideix quan actualitza la còpia instal·lada.

Per publicar canvis, edita [Verifart Demo](plugins/verifart-demo/) o [Verifart Producció](plugins/verifart/). Si el canvi és comú, aplica’l als dos entorns. Actualitza la versió a `plugin.json`, `.codex-plugin/plugin.json` i `.claude-plugin/plugin.json` de cada connector modificat. Executa `python3 check.py` abans de publicar.

Per demanar ajuda, escriu a [info@verifart.cat](mailto:info@verifart.cat). Evita publicar factures, NIF, dades personals o credencials a les incidències de GitHub.
