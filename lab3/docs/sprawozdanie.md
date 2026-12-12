Dariusz Homa

Wstęp do cyberbezpieczeństwa

Sprawozdanie z laboratorium 3

# Zadanie 1

## 1. Implementacja algorytmu RSA

Cała arytmetyka RSA (test pierwszości, algorytm Euklidesa, odwrotność modulo) jest zaimplementowana samodzielnie, bez bibliotek kryptograficznych. Z biblioteki standardowej użyto jedynie `pow(a, b, n)` (potęgowanie modularne) i modułu `secrets` (kryptograficzne źródło losowości).

**1. Wczytanie wiadomości.** Wiadomość jest czytana z pliku tekstowego. Wybrany alfabet: pełna tablica ASCII (znaki drukowalne). Funkcja `validate_ascii()` odrzuca tekst zawierający inne znaki.

**2. Podział na bloki.** Funkcja `split_into_blocks(text, 10)` dzieli tekst na bloki po 10 znaków; ostatni blok może być krótszy.

**3. Zamiana bloków na liczby.** Każdy znak traktowany jest jako cyfra w systemie o podstawie 256 (zapis big-endian):

m = c₀·256⁹ + c₁·256⁸ + … + c₉·256⁰

Funkcja `block_to_int()` realizuje to przez `int.from_bytes(block.encode("ascii"), "big")`. Zamiana jest odwracalna (`int_to_block()`): długość bloku odtwarzana jest z liczby bitów m, ponieważ drukowalne znaki ASCII nigdy nie mają kodu 0, więc pierwszy bajt jest zawsze niezerowy. Blok 10-znakowy daje liczbę co najwyżej 80-bitową.

**4. Generowanie klucza (2048 bitów).** Funkcja `generate_keypair(2048)`:

- losuje dwie różne liczby pierwsze p, q po 1024 bity. Kandydat ma ustawione dwa najstarsze bity, dzięki czemu n = p·q ma dokładnie 2048 bitów, oraz najmłodszy bit (liczba nieparzysta). Pierwszość sprawdzana jest testem Millera-Rabina z 40 rundami (prawdopodobieństwo błędu ≤ 4⁻⁴⁰), poprzedzonym dzieleniem przez małe liczby pierwsze;
- liczy n = p·q oraz φ(n) = (p − 1)(q − 1);
- przyjmuje e = 65537 i sprawdza, że gcd(e, φ(n)) = 1 (w przeciwnym razie losuje nowe p, q);
- liczy d = e⁻¹ mod φ(n) rozszerzonym algorytmem Euklidesa.

Program wypisuje kontrolę e·d mod φ(n) = 1.

**5–6. Szyfrowanie i deszyfrowanie blok po bloku.** Szyfrowanie: c = mᵉ mod n, deszyfrowanie: m = cᵈ mod n, wykonywane dla każdego bloku osobno.

**7. Weryfikacja.** Każdy odszyfrowany blok porównywany jest z blokiem oryginalnym; program wypisuje status OK/MISMATCH dla każdego bloku oraz podsumowanie.

## 2. Przykładowy wynik

```
RSA key: n has 2048 bits (p: 1024 bits, q: 1024 bits)
e = 65537
e*d mod phi = 1

Message length: 125 chars, 13 blocks

[ 0] 'RSA is an '   m=388769824220183705775648   c=0x23a096fc64c8787c...  -> 'RSA is an '   OK
[ 1] 'asymmetric'   m=460199674176765747685731   c=0x72cd1bfe315508cf...  -> 'asymmetric'   OK
...
[12] 'bers.'        m=422608794414               c=0x8951720574a8630e...  -> 'bers.'        OK

Verification: 13/13 blocks match
```

## 3. Odpowiedzi na pytania

**Dlaczego wybrano e = 65537?**

- Jest liczbą pierwszą, więc warunek gcd(e, φ(n)) = 1 jest spełniony, o ile e nie dzieli p − 1 ani q − 1, co jest bardzo mało prawdopodobne (a generator i tak to sprawdza).
- Szyfrowanie jest szybkie. 65537 = 2¹⁶ + 1, w zapisie binarnym 10000000000000001, czyli tylko dwie jedynki. Potęgowanie metodą „square-and-multiply” wymaga więc 16 podniesień do kwadratu i jednego mnożenia.
- Nie jest zbyt małe. Przy bardzo małym e (np. 3) i krótkiej wiadomości mᵉ może być mniejsze od n, a wtedy wiadomość odzyskuje się zwykłym pierwiastkiem.
- Jest to wartość domyślna w praktyce.

**Spróbuj zaszyfrować blok, którego wartość m ≥ n. Dlaczego RSA wymaga, aby m < n?**

Przy kluczu 2048-bitowym przypadek m ≥ n w tym programie nie wystąpi, bo blok 10-znakowy ma co najwyżej 80 bitów. Dlatego wygenerowano klucz 64-bitowy i zaszyfrowano nim pierwszy blok wiadomości:

```
block       = 'RSA is an '
m           = 388769824220183705775648 (79 bits)
n           = 15569118357327693677 (64 bits), m >= n: True
c           = 10628208308136851904
decrypt(c)  = 8938837711194660958
m mod n     = 8938837711194660958
decrypt(c) == m: False
decrypt(c) as bytes: b'|\r!\x89\xd0\x9f\xa0^'
```

Odszyfrowanie zwróciło m mod n, a nie m. Oryginalnego bloku nie da się odzyskać.

Wszystkie obliczenia RSA odbywają się modulo n. Szyfrowanie liczy c = mᵉ mod n = (m mod n)ᵉ mod n, więc szyfrogram zależy tylko od m mod n. Odszyfrowanie zwraca jedyną liczbę z przedziału [0, n) odpowiadającą c. Wiadomości m, m + n, m + 2n, … dają ten sam szyfrogram i są nierozróżnialne, więc przekształcenie przestaje być odwracalne. Dlatego RSA wymaga 0 ≤ m < n; w praktyce bloki dobiera się tak, by ich wartość była zawsze mniejsza od n.

**Dlaczego szyfrowanie identycznych bloków daje takie same szyfrogramy?**

Szyfrowanie c = mᵉ mod n jest funkcją deterministyczną: dla ustalonego klucza (n, e) ta sama liczba m zawsze daje to samo c. W „czystym” RSA nie ma żadnego elementu losowego. Pokazuje to szyfrowanie wiadomości z powtórzonym blokiem (klucz 2048-bitowy):

```
[0] 'ABCDEFGHIJ' -> c=0x50d90233bd35ecb93be7c9d5bcb18007...
[1] 'ABCDEFGHIJ' -> c=0x50d90233bd35ecb93be7c9d5bcb18007...
[2] 'KLMNOPQRST' -> c=0x7078cea12f0bbd7f0dc8e79edf05ccfa...
c[0] == c[1]: True
c[0] == c[2]: False
```

Konsekwencje:

- atakujący widzi, które bloki wiadomości się powtarzają;
- ponieważ klucz publiczny jest jawny, atakujący może zaszyfrować dowolnego kandydata i porównać wynik z przechwyconym szyfrogramem. Przy małej przestrzeni możliwych wiadomości (np. „TAK”/„NIE”) pozwala to odczytać wiadomość bez znajomości klucza prywatnego.

**Co to jest padding (np. OAEP) i jak rozwiązuje ten problem?**

Padding to uzupełnienie wiadomości dodatkowymi bajtami przed szyfrowaniem. W OAEP (Optimal Asymmetric Encryption Padding) przy każdym szyfrowaniu losowana jest nowa wartość, która jest mieszana z wiadomością za pomocą funkcji skrótu. Szyfruje się dopiero wynik tego przekształcenia.

Dzięki temu ta sama wiadomość szyfrowana dwa razy daje różne szyfrogramy. Identyczne bloki przestają być rozpoznawalne, a zaszyfrowanie kandydata i porównanie z szyfrogramem nic nie daje. Przy deszyfrowaniu losowa część jest usuwana i odzyskuje się oryginalną wiadomość.

# Zadanie 2

## 1. Faktoryzacja jako atak na RSA

Znając n = p·q, atakujący, który znajdzie p i q, liczy φ(n) i klucz prywatny d = e⁻¹ mod φ(n). Złamanie RSA sprowadza się więc do faktoryzacji n.

## 2. Metody faktoryzacji

**Dzielenie próbne.** Sprawdza podzielność n przez 2, a następnie przez kolejne liczby nieparzyste d = 3, 5, 7, …, ⌊√n⌋. Ponieważ p ≈ q ≈ √n, liczba iteracji wynosi około √n / 2, czyli złożoność O(√n) = O(2^(b/2)) dla b-bitowego n. Jedna iteracja to jedno dzielenie.

**Metoda rho Pollarda.** Generuje ciąg xᵢ₊₁ = xᵢ² + c mod n i wykrywa cykl metodą Floyda (żółw x i zając y poruszający się dwa razy szybciej). Ciąg modulo p zapętla się średnio po około √p krokach; wtedy gcd(|x − y|, n) daje dzielnik p. Złożoność O(√p) = O(n^¼) = O(2^(b/4)). Jedna iteracja to trzy obliczenia f(x) i jedno gcd. Wartości startowe są stałe (x₀ = 2, c = 1); jeśli gcd = n, próba jest ponawiana z kolejnym c.

Obie metody liczą iteracje i co 4096 iteracji sprawdzają limit czasu. Po jego przekroczeniu zwracają wynik oznaczony jako timeout, bez czynników p, q.

## 3. Metodyka pomiarów

- Środowisko: Apple M5, 16 GB RAM, Python 3.14.3; wszystkie pomiary wykonane na tej samej maszynie.
- Rozmiary n: 32, 40, 48, 56, 64, 72, 80, 88, 96, 128 bitów.
- Dla każdego rozmiaru wygenerowano 3 różne moduły n (tym samym generatorem kluczy co w zadaniu 1, p i q po połowie bitów). Wynik dla rozmiaru to średnia z 3 prób, ponieważ czas rho Pollarda zależy od konkretnego n, więc pojedynczy pomiar byłby niemiarodajny.
- Obie metody faktoryzowały te same wartości n, jedna po drugiej.
- Limit czasu pojedynczej próby: 300 s. Próba, która go przekroczyła, jest zapisana jako timeout i nie jest traktowana jako czas faktoryzacji.
- Jeśli metoda przekroczyła limit dla wszystkich 3 modułów danego rozmiaru, nie była uruchamiana dla większych rozmiarów. Czas rośnie z rozmiarem, więc wynikiem byłby tylko kolejny timeout.

## 4. Wyniki

*Tabela 1. Wyniki faktoryzacji dla obu metod (średnie z 3 modułów)*

| Bity | Metoda | Złamane | Średni czas | Średnia liczba iteracji |
|---:|---|:---:|---:|---:|
| 32 | dzielenie próbne | 3/3 | 0,963 ms | 26 895 |
| 32 | rho Pollarda | 3/3 | 0,091 ms | 232 |
| 40 | dzielenie próbne | 3/3 | 14,5 ms | 410 386 |
| 40 | rho Pollarda | 3/3 | 0,240 ms | 646 |
| 48 | dzielenie próbne | 3/3 | 275 ms | 7 272 725 |
| 48 | rho Pollarda | 3/3 | 1,24 ms | 3 262 |
| 56 | dzielenie próbne | 3/3 | 4,14 s | 111 922 455 |
| 56 | rho Pollarda | 3/3 | 5,51 ms | 12 163 |
| 64 | dzielenie próbne | 3/3 | 122,5 s | 1 779 845 689 |
| 64 | rho Pollarda | 3/3 | 24,3 ms | 47 032 |
| 72 | dzielenie próbne | 0/3 | timeout (> 300 s) | - |
| 72 | rho Pollarda | 3/3 | 106 ms | 192 501 |
| 80 | dzielenie próbne | - | pominięte | - |
| 80 | rho Pollarda | 3/3 | 393 ms | 746 028 |
| 88 | dzielenie próbne | - | pominięte | - |
| 88 | rho Pollarda | 3/3 | 1,72 s | 3 095 422 |
| 96 | dzielenie próbne | - | pominięte | - |
| 96 | rho Pollarda | 3/3 | 8,19 s | 13 259 936 |
| 128 | dzielenie próbne | - | pominięte | - |
| 128 | rho Pollarda | 0/3 | timeout (> 300 s) | - |

Za każdym razem, gdy faktoryzacja się zakończyła, znalezione p i q były poprawne (p·q = n).

![](../data/factorization_time.png){width=100%}

*Rysunek 1. Czas faktoryzacji w zależności od rozmiaru klucza (oś czasu w skali logarytmicznej)*

## 5. Porównanie metod

- Na wykresie z logarytmiczną osią czasu obie metody układają się w linie proste, czyli czas rośnie wykładniczo z liczbą bitów.
- Nachylenie jest różne: dzielenie próbne podwaja czas co ok. 1,9 bitu (teoria: co 2 bity, bo √n = 2^(b/2)), rho Pollarda co ok. 3,8 bitu (teoria: co 4 bity, bo n^¼ = 2^(b/4)).
- Przewaga rho Pollarda rośnie z rozmiarem: przy 32 bitach jest ok. 10× szybsza, przy 64 bitach ok. 5000× (24 ms wobec 122 s).
- W limicie 300 s dzielenie próbne złamało klucze do 64 bitów, rho Pollarda do 96 bitów.

Bardziej efektywną metodą jest rho Pollarda i to dla niej wykonano dopasowanie krzywych.

## 6. Dopasowanie krzywych

Dopasowano trzy modele t(b), gdzie b to rozmiar klucza w bitach, do średnich czasów rho Pollarda z rozmiarów 32–96 bitów (wszystkie próby udane). Model potęgowy i wykładniczy dopasowano metodą najmniejszych kwadratów jako proste w skali logarytmicznej.

*Tabela 2. Dopasowane modele czasu faktoryzacji metodą rho Pollarda*

| Model | Wzór | R² | R² (log t) |
|---|---|---:|---:|
| liniowy | t = 0,0808·b − 4,013 | 0,432 | brak (ujemne t) |
| potęgowy | t = 4,23·10⁻²¹ · b^10,52 | 0,543 | 0,972 |
| **wykładniczy** | **t = 2,219·10⁻⁷ · e^(0,1807·b)** | **0,994** | **0,999** |

![](../data/curve_fit.png){width=100%}

*Rysunek 2. Dopasowane krzywe i ich przedłużenie do 128 bitów*

Ponieważ czasy różnią się o pięć rzędów wielkości (od 0,09 ms do 8 s), głównym kryterium jest R² liczony dla log(t). Zwykłe R² zależy prawie wyłącznie od dwóch-trzech największych punktów.

Najlepiej dopasowany jest model wykładniczy (R² = 0,994, R² log = 0,999).

## 7. Uzasadnienie wyboru funkcji wykładniczej

- Wynika z teorii algorytmu. Rho Pollarda potrzebuje ~n^¼ iteracji. Dla b-bitowego n mamy n ≈ 2^b, więc liczba iteracji ≈ 2^(b/4) = e^(0,173·b). Dopasowany wykładnik 0,1807 (podwojenie co 3,84 bitu) jest bardzo bliski teoretycznemu 0,173 (podwojenie co 4 bity). Czas jest wykładniczy względem długości klucza, choć wielomianowy (potęgowy) względem wartości n.
- Potęga b^k nie pasuje: na wykresie log-log zakrzywia się, zaniża czasy na obu końcach zakresu, a dopasowany wykładnik 10,5 nie ma interpretacji w złożoności algorytmu. Przy 96 bitach przewiduje 3,1 s przy zmierzonych 8,2 s (model wykładniczy: 7,6 s).
- Model liniowy jest wykluczony: przewiduje ujemne czasy dla kluczy poniżej ~50 bitów i ignoruje to, że każdy dodatkowy bit mnoży czas o stały czynnik.
- Model logarytmiczny rośnie coraz wolniej, a dane rosną coraz szybciej, więc jest sprzeczny z danymi już jakościowo.

## 8. Ekstrapolacja

*Tabela 3. Szacowany czas złamania metodą rho Pollarda (model wykładniczy)*

| Rozmiar klucza | Szacowany czas złamania |
|---:|---|
| 96 bitów | 7,6 s (zmierzone: 8,2 s) |
| 128 bitów | ok. 2,5·10³ s ≈ 41 minut |
| 256 bitów | ok. 2,7·10¹³ s ≈ 870 tys. lat |
| 2048 bitów | ok. 10¹⁵⁴ s ≈ 10¹⁴⁶ lat |
| 3072 bitów | ok. 10²³⁴ s ≈ 10²²⁷ lat |
| 4096 bitów | ok. 10³¹⁵ s ≈ 10³⁰⁷ lat |

Oszacowanie dla 128 bitów jest spójne z pomiarem: żadna z trzech prób nie zmieściła się w limicie 300 s. Dla porównania wiek Wszechświata to ok. 1,4·10¹⁰ lat.

## 9. Czy można ufać prognozom dla 2048, 3072 i 4096 bitów?

Nie jako oszacowaniu rzeczywistego czasu złamania, z kilku powodów:

- Ekstrapolacja daleko poza dane. Model dopasowano do zakresu 32–96 bitów, a prognoza dla 2048 bitów wykracza ponad 20-krotnie poza ten zakres. Mały błąd współczynnika (dopasowane 0,1807 zamiast teoretycznego 0,1733) zmienia wynik o wiele rzędów wielkości: przy 2048 bitach różnica w wykładniku wynosi 0,0074·2048 ≈ 15, czyli czynnik e¹⁵ ≈ 3·10⁶.
- Istnieją szybsze metody. Do dużych liczb stosuje się algorytmy znacznie szybsze od rho Pollarda (np. sito ciała liczbowego), więc prognoza zawyża rzeczywisty czas złamania.
- Inne warunki sprzętowe. Pomiar dotyczy jednego rdzenia i Pythona. Atakujący może użyć zoptymalizowanego kodu i wielu komputerów naraz.

Co z prognoz wynika wiarygodnie: kierunek i skala wzrostu. Każdy dodatkowy bit wydłuża łamanie o stały czynnik, więc klucze 2048–4096 bitów są praktycznie nie do złamania na dzisiejszych komputerach.
