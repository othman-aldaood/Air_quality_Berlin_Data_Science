# -*- coding: utf-8 -*-  # <--- HINZUGEFÜGT (Sehr wichtig, muss in Zeile 1 stehen)
import pandas as pd
import os       # Um durch Ordner zu navigieren
import glob     # Um Dateien mit Mustern zu finden (z.B. *.csv)

print("Starte Skript zur Erstellung der TAGESWERTE Master-Datei...")

# --- 1. Metadaten Laden (PASSE DAS VIELLEICHT AN) ---
# Lade deine separate Datei mit den Stations-Infos.
# Stelle sicher, dass die Spalte mit den Codes (z.B. '010 Wedding') 'Stations-Code' heißt.
try:
    # Passe den Dateinamen an, falls deine Datei anders heißt!
    # HINZUGEFÜGT: encoding='latin1' (oder 'utf-8'), um deutsche Umlaute in der CSV zu lesen
    stations_info_df = pd.read_csv("stations_metadaten.csv", sep=';', encoding='latin1')
    print("Stations-Metadaten ('stations_metadaten.csv') erfolgreich geladen.")
except FileNotFoundError:
    print("WARNUNG: 'stations_metadaten.csv' nicht gefunden. Die Master-Datei wird KEINE Stations-Namen oder -Typen enthalten.")
    stations_info_df = None
except Exception as e:
    print(f"Fehler beim Laden der Metadaten: {e}")
    stations_info_df = None


# --- 2. Hauptverarbeitung ---

# Basis-Pfad (das Verzeichnis, in dem dieses Skript und die Ordner liegen)
base_path = '../Air_quality_Berlin_Data_Science/Berlin Data/Tagswert/Stoffe'

# <--- HINZUGEFÜGT: Ein Check, ob dein Pfad überhaupt existiert ---
if not os.path.exists(base_path):
    print(f"FEHLER: Der Pfad '{base_path}' wurde nicht gefunden.")
    print("Stelle sicher, dass du das Skript vom richtigen Ordner aus startest!")
    exit() # Beendet das Skript, da es sonst fehlschlägt
else:
    print(f"Pfad '{base_path}' erfolgreich gefunden.")
# --- Ende des Checks ---

# Liste der Ordner (Schadstoffe), die du verarbeiten willst
pollutant_folders = [
    "Feinstaub (PM10)",
    "Feinstaub (PM2,5)",  # Komma ist kein Problem, aber 'ü' wäre eines
    "Ozon",
    "Stickoxide",
    "Stickstoffdioxid",
    "Stickstoffmonoxid"
]

# Hier sammeln wir die einzelnen "long" DataFrames (einen pro Schadstoff)
all_pollutant_dfs = []

print("Starte Verarbeitung der Schadstoff-Ordner...")

# Schleife durch jeden Schadstoff-Ordner
for pollutant_name in pollutant_folders:
    print(f"\n--- Verarbeite Schadstoff: {pollutant_name} ---")
    
    # Baue den Pfad zu dem Ordner (z.B. "./Feinstaub (PM10)")
    folder_path = os.path.join(base_path, pollutant_name)
    
    # Finde ALLE CSV-Dateien in diesem Ordner (z.B. ..._2020.csv, ..._2021.csv)
    csv_files_in_folder = glob.glob(os.path.join(folder_path, "*.csv"))
    
    if not csv_files_in_folder:
        print(f"WARNUNG: Keine CSV-Dateien in '{folder_path}' gefunden. Überspringe.")
        continue

    print(f"Gefundene Dateien: {len(csv_files_in_folder)}")

    # Liste, um die DataFrames der einzelnen Jahre (z.B. 2020, 2021...) zu sammeln
    yearly_dfs_for_this_pollutant = []

    # Schleife durch jede CSV-Datei (jedes Jahr) für DIESEN Schadstoff
    for csv_file in csv_files_in_folder:
        try:
            # Lade die Datei, überspringe die ersten 4 Info-Zeilen (Header ist in Zeile 0)
            # <--- HINZUGEFÜGT: encoding='latin1' (liest Umlaute) ---
            # <--- GEÄNDERT: decimal=',' (Deutsche CSVs nutzen oft Komma für Dezimalzahlen) ---
            df = pd.read_csv(csv_file, 
                             sep=';', 
                             header=0, 
                             skiprows=[1, 2, 3, 4], 
                             decimal=',', 
                             encoding='latin1')
            yearly_dfs_for_this_pollutant.append(df)
        except Exception as e:
            print(f"  Fehler beim Lesen von {csv_file}: {e}")
            # <--- HINZUGEFÜGT: Hilfreicher Tipp bei Encoding-Fehlern ---
            if 'encoding' in str(e):
                print("  TIPP: Versuche 'encoding=\"utf-8\"' statt 'latin1'")

    if not yearly_dfs_for_this_pollutant:
        print(f"Keine Daten für {pollutant_name} geladen.")
        continue

    # 3. Kombiniere alle Jahre für DIESEN Schadstoff
    pollutant_df = pd.concat(yearly_dfs_for_this_pollutant, ignore_index=True)
    
    # 4. Spalte 1 umbenennen (ist 'Station', wird zu 'Datum')
    pollutant_df = pollutant_df.rename(columns={pollutant_df.columns[0]: 'Datum'})

    # 5. Der wichtigste Schritt: pd.melt()
    pollutant_df_long = pollutant_df.melt(id_vars=['Datum'], 
                                          var_name='Stations-Code', 
                                          value_name=pollutant_name)
    
    print(f"'{pollutant_name}' erfolgreich in 'long'-Format umgewandelt.")
    
    all_pollutant_dfs.append(pollutant_df_long)


# --- 3. Alles Zusammenführen (Merge) ---

if not all_pollutant_dfs:
    print("FEHLER: Keine Daten zum Zusammenführen vorhanden. Skript wird beendet.")
else:
    print("\n--- Führe alle Schadstoffe zu EINER Master-Datei zusammen ---")
    
    master_df = all_pollutant_dfs[0]
    
    for i in range(1, len(all_pollutant_dfs)):
        master_df = pd.merge(master_df, all_pollutant_dfs[i], 
                             on=['Datum', 'Stations-Code'], 
                             how='outer')
                             
    print(f"Master-Datei erstellt. Form (Zeilen, Spalten): {master_df.shape}")

    # --- 4. Stations-Metadaten Hinzufügen ---
    if stations_info_df is not None:
        print("Füge Stations-Metadaten hinzu...")
        final_master_df = pd.merge(master_df, stations_info_df, 
                                   on='Stations-Code', 
                                   how='left')
        print("Metadaten erfolgreich hinzugefügt.")
    else:
        print("WARNUNG: Keine Metadaten zum Hinzufügen vorhanden.")
        final_master_df = master_df

    # --- 5. Finales Cleaning & Speichern ---
    
    try:
        final_master_df['Datum'] = pd.to_datetime(final_master_df['Datum'], format='%d.%m.%Y')
    except Exception as e:
        print(f"Warnung: Datum konnte nicht konvertiert werden: {e}")

    final_master_df['Jahr'] = final_master_df['Datum'].dt.year
    final_master_df['Monat'] = final_master_df['Datum'].dt.month
    final_master_df['Wochentag'] = final_master_df['Datum'].dt.dayofweek

    # Speichere die fertige Master-Datei
    output_filename = "master_TAGESWERTE_2020-2025.csv"
    
    # <--- HINZUGEFÜGT: encoding='utf-8-sig' (Damit Excel Umlaute richtig öffnet) ---
    final_master_df.to_csv(output_filename, index=False, sep=';', encoding='utf-8-sig')
    
    print(f"\n🎉 ERFOLG! Deine Master-Datei wurde als '{output_filename}' gespeichert.")
    print("Diese Datei kannst du jetzt an Aaron und Hamdi schicken.")