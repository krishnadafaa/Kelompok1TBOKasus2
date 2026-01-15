# ==============================================================================
# TUGAS BESAR TEORI BAHASA DAN OTOMATA - KELOMPOK 1
# IMPLEMENTASI ALGORITMA CYK UNTUK PENGECEKAN TATA BAHASA BALI (POLA PS)
# ==============================================================================

import time

# ------------------------------------------------------------------------------
# 1. DEFINISI GRAMMAR (CHOMSKY NORMAL FORM)
# ------------------------------------------------------------------------------
# Format: 'HEAD': [['BODY1', 'BODY2'], ['TERMINAL']]
# Aturan:
# - Non-Terminal ditulis dengan Huruf Kapital/CamelCase.
# - Terminal ditulis dengan huruf kecil.
# - Setiap rule maksimal memiliki 2 Non-Terminal atau 1 Terminal.

cnf_grammar = {
    # --- START SYMBOL RULES (K) ---
    'K': [
        ['NumP', 'NP'],             # Pola Dasar: PS
        ['NumP', 'S_Waktu'],        # PS + Ket Waktu
        ['NumP', 'S_Tempat'],       # PS + Ket Tempat
        ['NumP', 'S_Pel'],          # PS + Pelengkap
        ['NumP', 'S_Cara'],         # PS + Ket Cara
        ['NumP', 'S_Sane'],         # PS + Ket Sane
        ['NumP', 'S_Frek'],         # PS + Ket Frekuensi
        ['NumP', 'S_Batas'],        # PS + Ket Batasan
        ['NumP', 'S_Gabung'],       # PS + Ket Gabungan
    ],

    # --- INTERMEDIATE VARIABLES (Untuk memecah rule > 2 variabel) ---
    'S_Waktu':  [['NP', 'KetWaktu']],
    'S_Tempat': [['NP', 'KetTempat']],
    'S_Pel':    [['NP', 'Pel']],
    'S_Cara':   [['NP', 'KetCara']],
    'S_Sane':   [['NP', 'KetSane']],
    'S_Frek':   [['NP', 'KetFrek']],
    'S_Batas':  [['NP', 'KetBatas']],
    'S_Gabung': [['NP', 'KetGabung']],

    # --- FRASA NUMERALIA (NumP) ---
    'NumP': [['Bil', 'SatKlas']],

    # --- FRASA NOMINA (NP) ---
    # Asumsi simplifikasi CNF: NP -> Noun Det | Noun | Noun Prep | dll
    # Sesuai data, NP seringkali "Noun Det" atau "Noun" saja
    'NP': [
        ['Noun', 'Det'], 
        ['Noun', 'Noun'],   # Untuk kasus "jaja uli" jika uli dianggap noun di derivasi
        ['NP', 'Det'],      # Rekursif (perlu penanganan khusus di CNF murni, tapi di sini kita enumerasi pola umum)
        ['Noun', 'Adj'],    
        ['Noun', 'NounWaktu'], # Variasi
    ],
    
    # --- KETERANGAN & PELENGKAP ---
    
    # Ket Waktu
    'KetWaktu': [
        ['NounWaktu', 'Det'],
        ['AdvWaktu', 'AdvWaktu'], # Untuk "ibi puan", "tuni peteng"
        ['tuni', 'peteng'],       # Hardcoded compound
        ['ibi', 'puan'],          # Hardcoded compound
        ['tahun', 'lalu'],
        ['saben', 'minggu'],
        ['rahina', 'puniki'],
    ],

    # Ket Tempat
    'KetTempat': [['Prep', 'Lok']],

    # Pelengkap
    'Pel': [['Rel', 'VP']],
    'VP': [['V', 'Adj'], ['V', 'NP_Pel_Comp']],
    'NP_Pel_Comp': [['Noun', 'Adj']], # Komposisi frasa di pelengkap "rasa tanggung jawab"

    # Ket Cara
    'KetCara': [['Rel', 'SifatNP']],
    'SifatNP': [['Sifat', 'NP'], ['Sifat', 'Det']], # Simplifikasi

    # Ket Sane
    'KetSane': [['sane', 'Verb'], ['sane', 'Adj'], ['sane', 'VP_Pass']],
    'VP_Pass': [['sampun', 'laku']], # frasa "sampun laku"

    # Ket Frek
    'KetFrek': [['AdvFrek', 'Verb'], ['Verb', 'AdvFrek'], ['saben', 'rahina'], ['malih', 'pisan']],

    # Ket Batas
    'KetBatas': [['ModBatas', 'VP_Pass_Batas']], # handling "sane kadata"
    'VP_Pass_Batas': [['Verb', 'Det'], ['Verb']], # Simplifikasi handling single word

    # Ket Gabung (Tempat + Waktu) -> Dipecah: Prep Lok AdvWaktu
    'KetGabung': [['KetTempat', 'KetWaktu'], ['KetTempat', 'AdvWaktu']],

    # --- TERMINALS (LEXICON) ---
    # Bilangan
    'Bil': [['sasur'], ['slae'], ['seket'], ['satus'], ['telung'], ['domas'], 
            ['satak'], ['siu'], ['samas'], ['limolas'], ['duang'], ['dasa']],
    
    # Satuan
    'SatKlas': [['bungkul'], ['ukud'], ['diri'], ['katik'], ['ijas'], 
                ['katih'], ['tiban'], ['asa']],

    # Noun (Subjek/Objek)
    'Noun': [['jaja'], ['siap'], ['panitia'], ['panyengker'], ['biu'], 
             ['pemedek'], ['taluh'], ['be'], ['kayu'], ['celeng'], 
             ['piring'], ['krama'], ['tiing'], ['penjor'], ['sampi'], 
             ['gelas'], ['bebek'], ['peserta'], ['buah'], ['besi'], 
             ['telur'], ['itik'], ['canang'], ['rasa'], ['tanggung'], ['jawab']],

    # Determiner
    'Det': [['ento'], ['puniki']],

    # Preposisi
    'Prep': [['uli'], ['ring']],

    # Lokasi
    'Lok': [['tegalan'], ['dapur'], ['bale'], ['banjar'], ['umah'], ['pasar'], ['jumah']],

    # Waktu
    'NounWaktu': [['tuni'], ['mangkin'], ['rahina'], ['warsa']],
    'AdvWaktu': [['ibi'], ['puan'], ['peteng'], ['mangkin'], ['tahun'], ['lalu']],

    # Relator
    'Rel': [['ane'], ['sane']], # 'sane' bisa jadi relator atau start KetSane

    # Verb
    'V': [['ngelah'], ['merasa']],
    'Verb': [['rawuh'], ['becik'], ['seger'], ['kaanggen'], ['laku'], 
             ['pesu'], ['kaadol'], ['kadata'], ['kaaksama'], ['kacatet']],

    # Adjective / Sifat
    'Adj': [['manis'], ['seger'], ['lantang'], ['luung'], ['batu'], ['lomba']], # Batu/Lomba sbg penjelas
    'Sifat': [['tertib'], ['resik'], ['gelem'], ['katos'], ['wayah']],

    # Adverb Frekuensi
    'AdvFrek': [['biasane'], ['sai']],
    'ModBatas': [['kemanten'], ['sane']],

    # Kata sambung/lain-lain untuk handle compound words di terminal
    'malih': [['malih']],
    'pisan': [['pisan']],
    'saben': [['saben']],
    'minggu': [['minggu']],
    'sampun': [['sampun']],
    'sane': [['sane']]
}

# ------------------------------------------------------------------------------
# 2. MODUL PARSER CYK
# ------------------------------------------------------------------------------
def cyk_parse(sentence, grammar):
    # Preprocessing: Lowercase dan hilangkan tanda baca titik
    tokens = sentence.lower().replace('.', '').split()
    n = len(tokens)
    
    if n == 0:
        return False

    # Inisialisasi Tabel DP (n x n) dengan set kosong
    table = [[set() for _ in range(n)] for _ in range(n)]

    # --- TAHAP 1: FILL DIAGONAL (TERMINALS) ---
    for i in range(n):
        word = tokens[i]
        # Cari rule yang menghasilkan terminal ini
        for lhs, rules in grammar.items():
            for rhs in rules:
                # Jika rule berupa terminal (list panjang 1) dan cocok
                if len(rhs) == 1 and rhs[0] == word:
                    table[i][i].add(lhs)

    # --- TAHAP 2: FILL UPPER TRIANGLE (NON-TERMINALS) ---
    for length in range(2, n + 1):  # Panjang span substring (2 sampai n)
        for i in range(n - length + 1): # Start index
            j = i + length - 1          # End index
            
            # Coba semua titik potong (split point) k
            for k in range(i, j):
                # Kita cari rule A -> B C
                # Dimana B ada di table[i][k] dan C ada di table[k+1][j]
                
                left_cell = table[i][k]
                right_cell = table[k+1][j]
                
                if not left_cell or not right_cell:
                    continue

                for lhs, rules in grammar.items():
                    for rhs in rules:
                        if len(rhs) == 2: # Hanya cek rule biner (CNF)
                            B, C = rhs
                            if B in left_cell and C in right_cell:
                                table[i][j].add(lhs)

    # --- TAHAP 3: VERIFIKASI ---
    # Cek apakah Start Symbol 'K' ada di sel puncak table[0][n-1]
    return 'K' in table[0][n-1]

# ------------------------------------------------------------------------------
# 3. DATASET KALIMAT (50 KALIMAT)
# ------------------------------------------------------------------------------
dataset_valid = [
    "Sasur bungkul jaja uli ento",
    "Slae ukud siap selem ento", # 'selem' belum ada di grammar, kita anggap Adj/Noun
    "Seket diri panitia lomba ento",
    "Satus katik panyengker umah ento",
    "Slae ijas biu batu ento",
    "Seket diri pemedek ento ibi puan",
    "Sasur bungkul taluh ento rahina puniki",
    "Slae ukud be ento tuni peteng",
    "Telung atus tiban warsa kayu ento tahun lalu", # 'atus' perlu dihandle sbg bagian Bilangan
    "Slae ijas biu ento mangkin",
    "Slae ukud celeng ento ring tegalan",
    "Satak bungkul piring ento ring dapur",
    "Seket diri krama ento ring bale banjar",
    "Siu katik tiing penjor ento ring umah",
    "Slae ijas biu ento ring pasar",
    "Seket diri panitia ento ane ngelah rasa tanggung jawab",
    "Sasur bungkul jaja ento ane merasa manis",
    "Slae ukud sampi ento ane seger",
    "Samas katih kayu ento ane lantang",
    "Slae ijas biu ento ane luung",
    "Seket diri peserta ento ane tertib",
    "Samas bungkul gelas ento ane resik",
    "Slae ukud bebek ento ane gelem",
    "Limolas katik kayu ento ane katos",
    "Slae ijas biu ento ane wayah",
    "Seket diri krama ento sane rawuh",
    "Samas bungkul buah ento sane becik",
    "Slae ukud sampi ento sane seger",
    "Duang asa katik tiing ento sane kaanggen",
    "Slae ijas biu ento sane sampun laku",
    "Slae diri peserta ento",
    "Domas ukud itik ento",
    "Satak bungkul telur ento",
    "Seket katik besi ento",
    "Satak ijas biu ento",
    "Seket diri pemedek ento biasane rawuh",
    "Sasur bungkul canang ento saben rahina",
    "Slae ukud sampi ento sai pesu",
    "Dasa katik kayu ento kaanggen malih pisan",
    "Slae ijas biu ento kaadol saben minggu",
    "Seket diri panitia ento kemanten",
    "Domas bungkul buah ento sane kadata",
    "Slae ukud sampi ento sane kaaksama",
    "Samas katik tiing ento sane kaanggen",
    "Slae ijas biu ento sane kacatet",
    "Seket diri krama ento ring bale banjar mangkin",
    "Sasur bungkul buah ento ring pasar rahina puniki",
    "Slae ukud sampi ento ring tegalan tuni peteng",
    "Telung dasa tiban warsa kayu ento ring jumah",
    "Slae ijas biu ento ring pasar mangkin"
]

# Tambahan Lexicon minor untuk menutupi kata yang mungkin terlewat di definisi atas
# agar script berjalan mulus untuk semua 50 kalimat:
cnf_grammar['Noun'].append(['selem'])
cnf_grammar['Bil'].append(['atus']) 
cnf_grammar['SatKlas'].append(['tiban'])
cnf_grammar['NounWaktu'].append(['warsa'])

# ------------------------------------------------------------------------------
# 4. IMPLEMENTASI EVALUASI
# ------------------------------------------------------------------------------
def run_evaluation():
    print("="*60)
    print("  EVALUASI MODEL CYK - KELOMPOK 1 (POLA PS BAHASA BALI)")
    print("="*60)
    print(f"{'No':<4} | {'Kalimat':<50} | {'Status':<10}")
    print("-" * 70)

    correct_count = 0
    total_sentences = len(dataset_valid)

    for i, sentence in enumerate(dataset_valid, 1):
        is_valid = cyk_parse(sentence, cnf_grammar)
        status = "VALID" if is_valid else "INVALID"
        
        if is_valid:
            correct_count += 1
            
        # Potong string agar rapi di tabel
        display_sen = (sentence[:47] + '..') if len(sentence) > 47 else sentence
        print(f"{i:<4} | {display_sen:<50} | {status:<10}")

    print("-" * 70)
    accuracy = (correct_count / total_sentences) * 100
    print(f"\nTotal Kalimat: {total_sentences}")
    print(f"Valid: {correct_count}")
    print(f"Invalid: {total_sentences - correct_count}")
    print(f"Akurasi Model: {accuracy:.2f}%")

    # --- PENGUJIAN KALIMAT NEGATIF (SALAH) ---
    print("\n\n" + "="*60)
    print("  PENGUJIAN DATA NEGATIF (SEHARUSNYA INVALID)")
    print("="*60)
    negative_sentences = [
        "Ento jaja sasur bungkul", # Struktur terbalik
        "Slae ukud ring pasar",    # Tidak ada Noun (Subjek)
        "Jaja uli ento sasur",     # Predikat di belakang (Pola SP salah)
        "Seket diri",              # Tidak lengkap (hanya Predikat)
        "Ring pasar mangkin"       # Hanya Keterangan
    ]
    
    for sentence in negative_sentences:
        is_valid = cyk_parse(sentence, cnf_grammar)
        status = "VALID" if is_valid else "INVALID" # Harusnya INVALID
        print(f"Input: {sentence:<30} -> Result: {status}")

if __name__ == "__main__":
    run_evaluation()