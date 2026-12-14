<img src="./verifart.png" width="82" alt="Verifart" align="right">

# Connectors de Verifart

Gestiona la facturació en català des del teu assistent d’IA. Pots consultar contactes i factures, preparar pressupostos i albarans, registrar compres i importar l’històric del negoci.

[Web](https://verifart.cat) · [Guia del connector](https://verifart.cat/docs/mcp/) · [Format dels arxius](https://verifart.cat/docs/format-arxiu/) · [Privadesa](https://verifart.cat/privadesa/)

## Tria l’entorn

| Connector | Ús | Compte | ZIP per a ChatGPT |
| --- | --- | --- | --- |
| **Verifart Demo** | Proves amb dades fictícies | [demo.verifart.cat](https://demo.verifart.cat) | [Descarrega la demo](https://demo.verifart.cat/verifart-chatgpt.zip) |
| **Verifart Producció** | Dades reals del negoci | [app.verifart.cat](https://app.verifart.cat) | [Descarrega producció](https://app.verifart.cat/verifart-chatgpt.zip) |

Cada entorn té dades i autoritzacions independents. Abans de connectar-te, entra al compte de Verifart corresponent i revisa l’acord de tractament. Si tens el connector antic que apuntava a la demo, retira’l abans d’instal·lar els nous.

## Instal·lació a ChatGPT Desktop

1. Obre **Connectors → Afegeix → Afegeix un mercat web**. El nom pot variar segons la versió de l’app.
2. Escriu `verifart/plugins` a **Font**. Posa `main` a **Referència Git** i deixa **Camins parcials** buit.
3. Afegeix el marketplace. Obre **Navega pel directori**, tria **Verifart** i instal·la el connector de l’entorn que vols fer servir.
4. Comprova el domini a la pantalla d’autorització i revisa els permisos. Si el directori no s’actualitza, reinicia l’app.
5. Obre un xat nou i prova «Amb Verifart Demo, mostra’m els pressupostos pendents sense modificar cap dada».

Si prefereixes el ZIP, descarrega’l de la taula i importa’l a **Plugins** al web de ChatGPT quan el teu compte tingui aquesta opció. Tria una sola via d’instal·lació per entorn.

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

Configura **Streamable HTTP** i **OAuth** amb registre dinàmic. La connexió directa al servidor dona accés a les eines. Els paquets també inclouen les instruccions de treball general i d’importació.

- Demo — `https://demo.verifart.cat/mcp`
- Producció — `https://app.verifart.cat/mcp`

La connexió inicial demana permisos de lectura. Revisa qualsevol ampliació abans d’autoritzar-la. Pots revocar l’accés a **Configuració → Aplicacions autoritzades** de Verifart.

## Actualitzacions i ajuda

El catàleg es genera a partir dels ZIP públics dels dos entorns. GitHub en comprova els canvis diàriament. El moment en què el client actualitza la còpia instal·lada depèn del client. Els ZIP importats manualment s’actualitzen per separat.

Per demanar ajuda, escriu a [info@verifart.cat](mailto:info@verifart.cat). Evita publicar factures, NIF, dades personals o credencials a les incidències de GitHub.
