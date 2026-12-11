# Testy i diagnostyka

## Wynik testu połączonego v2 + Water Fix — 11.12.2026

Na podstawie dostarczonych przez użytkownika logów gry i raportu monitora, z pominięciem danych osobowych i ścieżek lokalnych.

```text
DLL MATCH: QuickSave v2
[GK2 QuickSave v2] ACTIVE - F5 ready
[GK2 QuickSave v2] F5 detected
[GK2 QuickSave v2] START - calling SaveSystem.Save
Save: free disk space is not read yet, saving without the check
Save slotData.slotName:[PC_1]
Serialized save length: 16868569
[GK2 QuickSave v2] SUCCESS - game and slot data written
```

| Obserwacja | Wynik |
|---|---|
| Wykrycie F5 | 20:58:58.988 (czas lokalny raportu) |
| Rozpoczęcie zapisu | 20:58:58.990 |
| Potwierdzenie sukcesu | 20:59:00.010 |
| Czas pomiędzy START a SUCCESS | 1,020 s wg znaczków monitora, nie precyzyjny pomiar funkcji |
| Slot | PC_1 |
| Rozmiar | 16 868 569 B |
| Pliki | zmienione PC_1.dat i PC_1.info oraz trzy pary kopii zapasowych |
| Po zapisie | log zawiera dalsze zdarzenia rozgrywki |

Ostrzeżenie o braku odczytu wolnego miejsca na dysku nie zatrzymało zapisu. Nie jest ono dowodem awarii, ale przypomina o konieczności zachowania odpowiedniego miejsca na zapisy. W logach gry występowały także ostrzeżenia dotyczące serializacji i obiektów świata niezwiązane jednoznacznie z F5; część była obecna już przed modyfikacją. Nie przeprowadzono pełnego audytu poprawności całej gry.

## Testy do wykonania

- [x] QuickSave v2 — aktywacja, wykrycie F5, callback sukcesu i zmiana danych na dysku.
- [x] Samodzielne v1/v2 zbudowane i zweryfikowane statycznie.
- [x] Ponowne połączenie z Water Fix daje bitowo te same DLL co poprzednie wersje.
- [ ] Samodzielne v2: test w uruchomionej grze.
- [ ] Potwierdzenie widoczności i poprawnej treści powiadomienia ekranowego.
- [ ] Ponowne wczytanie: po F5 bez spania sprawdzić ekwipunek, pozycję, czas i postęp zadań.
- [ ] Powtórzyć zapis w trakcie zwykłej pracy postaci.
- [ ] Sprawdzić oczekiwane blokady w menu, pauzie, ładowaniu i podczas snu na kopii zapisu.
- [ ] Potwierdzić, że zwykły zapis podczas snu i kopie zapasowe nadal działają po wielu zapisach.
- [ ] Sprawdzić działanie zdarzenia `AfterSleep` po ponownym wczytaniu stanu zapisanego bez snu.
- [ ] Test przenośnej wersji skryptów PowerShell na Windows po zmianie parametru ścieżki.

## Dalszy rozwój (pomysły, niegotowe funkcje)

Oddzielny slot szybkiego zapisu, automatyczny zapis, dźwięk powiadomienia i przyszłe wsparcie innych wersji gry. Najpierw należy zakończyć test poprawnego wczytywania v2. Aktualizacje gry wymagają ponownej analizy tokenów i metadanych; nie wystarczy pominąć kontroli skrótu.
