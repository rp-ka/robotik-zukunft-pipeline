# Freigaben F007

- 22.12.2026 20:03, RP auf der Entscheidungskarte „Welches neue Ende nach 'Eigentümerin' soll F007 bekommen?“: „A Chefin zieht ein“.
- 22.12.2026 20:11, RP im Projekt-Chat: „F007 freigegeben. Es muss allerdings noch kenntlich gemacht werden, dass es wirklich ein Casting ist, vielleicht noch mit so einem schlecht gemalten Schild in dem Video, handgemalten Schild, wo Casting draufsteht oder sowas. Das muss noch klar rein. Über dem Sofa oder so. Danach automatisch freigeben, bitte.“ Schild ist in `muse.md` (Stand 97f81ac). Das ist Freigabe 2; den Status `skript-freigegeben` setzt RP selbst, Claude produziert auf Grundlage dieser Nachricht.
- 22.12.2026 22:24, RP: „F007 per 11 Labs angleichen.“ Bergers Sätze in Clip 1, 3, 4 per ElevenLabs Speech-to-Speech (Melanie N31pnr41TU5TRfMiGOSR, Stimme der Vorlage) angeglichen, make_sts.py; Test mit Klon AEg7g0li2z8HrEKGPRpW verworfen (zu tief).
- 22.12.2026 22:38, RP: „F00 7 im Übergang zwischen zwei Clips taucht irgendwie ein merkwürdiges "Zimmer" auf. Das passt irgendwie nicht.“ Ursache: Muse-Rest „Zimmer“ in den ersten 0,3 s von Clip 4 (Übergang 3 → 4); stummgeschaltet (make_sts.py MUTE). Einblendung „ZIMMER.“ entfernt (Drehbuch 6fb5da0).
- 22.12.2026 22:45, RP „ja“ auf die Frage „Gibst du F007 so frei, mit Thumbnail C am Montag, 4.1., 18 Uhr?“ (Fassung ohne „Zimmer“).
