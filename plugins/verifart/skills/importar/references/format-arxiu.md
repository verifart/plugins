# Format d’intercanvi de Verifart, versió 1

L’exportació inclou el perfil fiscal, l’agenda, el catàleg de serveis actiu i les factures registrades de l’espai. Inclou les compres si estan activades.

## Fitxers i relacions

El ZIP porta un `manifest.json` a l’arrel. L’exportador hi escriu, per exemple, `{"format":"verifart","version":1,"createdAt":"2026-12-09T12:00:00.000Z"}`. El lector comprova que la versió sigui 1. La importació admet fins a 90 MiB de ZIP, 256 MiB descomprimits, 4.096 entrades, 32 MiB per document i 32 MiB per al conjunt de taules i manifest. L’exportació i la còpia a Drive admeten fins a 90 MiB de ZIP, inclòs el directori, amb el mateix límit d’entrades i taules. El ZIP de Verifart desa els documents sense recomprimir-los.

| Fitxer opcional | Una fila per | Camps |
| --- | --- | --- |
| `perfil.csv` | Titular de l’espai | `nom, nif, adreca, opcions` |
| `contactes.csv` | Client o proveïdor | `id, nom, nif, pais, adreca, email, empresa` |
| `serveis.csv` | Servei | `nom, preu_unitari, iva_pct, recarrec_pct` |
| `factures.csv` | Venda emesa o compra registrada | `id, tipus, numero, data, data_expedicio, venciment, referencia, contacte, nom, nif, pais, adreca, email, empresa, titular, nif_titular, adreca_titular, operacio, retencio_pct, base, iva, recarrec, compensacio, retencio, total, a_pagar, iva_deduible, cost_professional, despesa, capitalitzat, anullacio, opcions` |
| `linies.csv` | Concepte d’una factura, en ordre d’impressió | `factura, concepte, quantitat, preu_unitari, iva_pct, recarrec_pct, base, iva, recarrec, total_linia, tipus_agrari` |
| `documents.csv` | Vincle entre una factura i un fitxer | `factura, rol, fitxer, nom, sha256` |
| `existencies.csv` | Valoració trimestral | `nif, any, trimestre, activitat, obertura_centims, tancament_centims` |
| `ajustos.csv` | Ajustos del període | `nif, any, trimestre, opcions` |
| `activitat.csv` | Esborrany de venda, pressupost, albarà o justificant fiscal | `tipus, id, nif, contacte, dades` |
| `documents/` | Document binari | PDF de la venda, justificant de compra o adjunt. |

Un ZIP amb el manifest i `contactes.csv` serveix per importar únicament l’agenda. Cada CSV present conserva tota la seva capçalera. Es poden reordenar les columnes. Exportar un espai buit proporciona les capçaleres per preparar un fitxer nou.

- Els CSV segueixen les convencions RFC 4180. Fan servir UTF-8, comes, cometes dobles i salts de línia CRLF. El lector també accepta LF i UTF-8 sense BOM. Les cometes dins d’un camp es dupliquen. En exportar, els textos que comencen com una fórmula de full de càlcul es protegeixen amb un apòstrof. Un apòstrof inicial literal es duplica. La lectura desfà aquest escapament.
- Les dates són `AAAA-MM-DD`. Els imports són euros amb punt decimal, els preus unitaris admeten vuit decimals i els percentatges s’expressen com `21` per al 21 %. Un tipus d’IVA buit indica absència d’IVA repercutit. `empresa` val `1` o `0` i `pais` és el codi de dues lletres. Els NIF i números de factura són text.
- A `factures.csv`, `tipus` és `venda` o `compra`. `data` és el dia de l’operació. `numero` és el número registrat. En compres, `referencia` conté el número que figura al justificant. `nom`, `nif` i `adreca` descriuen l’altra part tal com constava a la factura. `titular`, `nif_titular` i `adreca_titular` descriuen l’empresa de l’espai.
- En una compra, `cost_professional` és la suma de la despesa imputable immediata (`despesa`) i el cost incorporat als béns (`capitalitzat`). La importació comprova el repartiment amb la classificació de les línies. Cada bé inclou la seva clau a `opcions.purchaseLines[].asset.key`.
- `contacte` correspon a l’`id` del contacte dins del paquet. Si s’omet l’agenda, les dades de la factura permeten identificar el contacte pel NIF o crear-lo. Per a un contacte històric sense NIF cal un UUID estable.
- `factura` a les línies i els documents correspon a l’`id` de la factura dins del paquet. Cada factura necessita almenys una línia. El número, el NIF de l’emissor i el tipus identifiquen la factura entre espais.
- `operacio` pren els valors `domestic`, `eu-goods`, `eu-services` o `foreign-services`. Una compra pendent de classificació pot portar `unclassified`. Les quotes i els totals preserven els arrodoniments del document. Amb inversió del subjecte passiu, l’IVA autorepercutit queda fora de `total_linia` i de `total`. `a_pagar` és `total` menys `retencio`. Les anul·lacions porten el motiu a `anullacio`.
- En [compres de règim general](api.md#compres-internacionals) (`domestic`) de qualsevol país, deixa `iva_pct` buit quan la línia no porti IVA espanyol i posa la quota a zero. Inclou al preu els impostos estrangers no recuperables. Escriu `0` a `iva_pct` només per al tipus explícit del 0 %. Amb autorepercussió cal un tipus positiu.
- `opcions` conté un objecte JSON per als camps específics de Verifart, com l’activitat fiscal, el règim agrari, el cobrament o la factura rectificada. En preparar factures externes per a un espai amb el perfil complet, es pot deixar buit. L’exportació inclou els valors històrics.
- Cada venda necessita un document amb `rol=original` i contingut PDF. En compres, l’original és opcional i pot ser també un ZIP de justificants que es conserva íntegre. Altres fitxers vinculats tenen `rol=adjunt`. `fitxer` és una ruta relativa sota `documents/`, `nom` és el nom visible i `sha256` és l’empremta hexadecimal en minúscules dels bytes.

Si vens d’un altre programa de facturació, exporta’n els llistats i adapta’ls a les capçaleres anteriors abans d’importar-los.

## Resultat d’una importació

El resum compta perfils, contactes, serveis i factures. Les línies i els documents formen part de la seva factura. Una coincidència completa es compta com a idèntica. Si canvien les dades, les línies o els adjunts, es conserva el registre local i es mostra el conflicte. Els serveis es comparen pel nom normalitzat i els contactes pel NIF. Cada factura conserva la seva pròpia fitxa històrica del client o proveïdor.

Un perfil buit pot recuperar el del ZIP. Per incorporar factures, el NIF del titular ha de coincidir amb el del perfil de destinació. Activa les compres o el catàleg a l’espai de destinació si vols incorporar aquests registres. Les rectificatives es vinculen al seu original pel número i l’emissor. Les factures anul·lades conserven l’estat i queden excloses dels llibres efectius.

La pujada retorna HTTP 202 amb l’identificador de la importació. La URL de la capçalera `Location` permet consultar l’estat, els passos completats i els recomptes. El Worker comprova els originals i registra l’històric per lots. Cada factura es confirma amb totes les seves línies i fitxers. Si apareix un error, el resum conserva els lots confirmats. Una feina en pausa es pot reprendre a la interfície o amb `POST /api/v1/archive/imports/{id}/resume`. Per a un error de format, corregeix el ZIP i importa’l de nou. Les coincidències es compten com a idèntiques. Les vendes conserven el PDF i la numeració, sense generar altes fiscals, anul·lacions, correus ni aprovacions. La següent emissió ordinària té en compte els números històrics de la mateixa sèrie.

Abans de passar de la demo a producció, revisa els CSV i els originals. El ZIP també pot contenir factures de prova. Si les importes, poden alterar els llibres i la numeració. Activa les funcionalitats que vulguis exportar abans de descarregar el ZIP. Si estan desactivades, se n’ometen les compres, els serveis o les existències i els ajustos fiscals corresponents.

El fitxer opcional `activitat.csv` serveix per restaurar còpies de Verifart. Mantén intactes els identificadors i les dades JSON de les files `draft`, `quote`, `note` i `receipt`. Els seus fitxers es vinculen a `documents.csv` amb `tipus/id`. L’importador recupera primer les factures, després els esborranys, els albarans, els pressupostos i els justificants. Activa les mateixes funcionalitats als dos comptes. Revisa els conflictes si falten destinacions de conversions o hi ha números ocupats. Les aprovacions en curs es recuperen com a esborranys.

Les converses, les credencials, els correus, les cues i la cadena VERI·FACTU queden fora del ZIP. Drive arxiva per separat els XML i les respostes disponibles. Una còpia anterior sense `activitat.csv` continua sent vàlida.
