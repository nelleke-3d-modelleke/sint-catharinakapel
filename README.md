# Sint-Catharinakapel – FreeCAD-model

<a href="https://nelleke-3d-modelleke.github.io/sint-catharinakapel/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/sint-catharinakapel/)**

![sint-catharinakapel](renders/geheel.png)

Kapel van het vroegere klooster en bejaardenhuis Sint-Catharina, Sint-Catharinaplein 25 in Bergen op Zoom. Gebouwd in 1894-1895 naar ontwerp van C.P. van Genk en in 1933 met twee traveeën en een nieuwe voorgevel verlengd door de gebroeders Oomen. Rijksmonument 517119. Het model toont de buitenkant zoals op foto's uit 2001 en 2004; het interieur zit er niet in.

- `model/Sint_Catharinakapel.FCStd` – mm, x = oost, y = noord, z = 0 = NAP +6,61 m, oorsprong = midden van de omtrek van de kapel.
- `scripts/`: `bouw.sh`, `inkleuren.py`, `renders.sh`.

## Bronnen
Omschrijving in het Rijksmonumentenregister, drie foto's van de Rijksdienst voor het Cultureel Erfgoed (2001), drie foto's op Reliwiki (2004), laserhoogte, luchtfoto's en gebouwenregister. De volledige lijst met makers, licenties en ophaaldatum staat in [`referentie/RECHTEN.md`](referentie/RECHTEN.md).

## Maten
- Nokken, dakhellingen, richting en ligging: laserhoogte (AHN), middelste afwijking 5,5 cm.
- Gevels, vensters, steunberen, portaal en dakruiter: vier foto's samen teruggerekend, gemiddeld 1 tot 3 pixels verschil, dus enkele centimeters.

## Aangenomen
- De zuidzuidoostkant, tegen de andere gebouwen: gespiegeld van de andere kant.
- De binnenkant van de vensters (loodpatroon), de rug van de sacristie en de dakopbouw aan de zuidkant (alleen op de luchtfoto te zien).
- Het beeld van Catharina en de klok zijn vereenvoudigd.
- Hagen, paden en vlaggenmast volgen de foto's van 2001; de buurpanden zijn van nu.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's van Beeldmateriaal.nl via PDOK (CC BY 4.0, uitsnede) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI). Foto's van anderen zijn niet opgenomen.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/sint-catharinakapel/) bij. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling). Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
