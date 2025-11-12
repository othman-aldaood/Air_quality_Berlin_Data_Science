import pandas as pd
import os       # Um durch Ordner zu navigieren
import glob     # Um Dateien mit Mustern zu finden (z.B. *.csv)

print("Starte Skript zur Erstellung der TAGESWERTE Master-Datei...")

# --- 1. Metadaten Laden (PASSE DAS VIELLEICHT AN) ---
# Lade deine separate Datei mit den Stations-Infos.
# Stelle sicher, dass die Spalte mit den Codes (z.B. '010 Wedding') 'Stations-Code' heißt.
try:
    # Passe den Dateinamen an, falls deine Datei anders heißt!
    stations_info_df = pd.read_csv("stations_metadaten.csv", sep=';')
    print("Stations-Metadaten ('stations_metadaten.csv') erfolgreich geladen.")
except FileNotFoundError:
    print("WARNUNG: 'stations_metadaten.csv' nicht gefunden. Die Master-Datei wird KEINE Stations-Namen oder -Typen enthalten.")
    stations_info_df = None
except Exception as e:
    print(f"Fehler beim Laden der Metadaten: {e}")
    stations_info_df = None


# --- 2. Hauptverarbeitung ---

# Basis-Pfad (das Verzeichnis, in dem dieses Skript und die Ordner liegen)
# '.' bedeutet 'aktuelles Verzeichnis'
base_path = '.' 

# Liste der Ordner (Schadstoffe), die du verarbeiten willst
# (Genau wie in deinem 'ls -l' Output)
pollutant_folders = [
    "Feinstaub (PM10)",
    "Feinstaub (PM2,5)",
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
            df = pd.read_csv(csv_file, sep=';', header=0, skiprows=[1, 2, 3, 4], decimal='.')
            yearly_dfs_for_this_pollutant.append(df)
        except Exception as e:
            print(f"  Fehler beim Lesen von {csv_file}: {e}")

    if not yearly_dfs_for_this_pollutant:
        print(f"Keine Daten für {pollutant_name} geladen.")
        continue

    # 3. Kombiniere alle Jahre für DIESEN Schadstoff
    # (z.B. PM10_2020 + PM10_2021 + ... zu einer großen PM10-Tabelle)
    pollutant_df = pd.concat(yearly_dfs_for_this_pollutant, ignore_index=True)
    
    # 4. Spalte 1 umbenennen (ist 'Station', wird zu 'Datum')
    pollutant_df = pollutant_df.rename(columns={pollutant_df.columns[0]: 'Datum'})

    # 5. Der wichtigste Schritt: pd.melt()
    # value_name ist jetzt der Name des Ordners (z.B. "Feinstaub (PM10)")
    pollutant_df_long = pollutant_df.melt(id_vars=['Datum'], 
                                          var_name='Stations-Code', 
                                          value_name=pollutant_name)
    
    print(f"'{pollutant_name}' erfolgreich in 'long'-Format umgewandelt.")
    
    # Füge den fertigen "long" DataFrame zur Hauptliste hinzu
    all_pollutant_dfs.append(pollutant_df_long)


# --- 3. Alles Zusammenführen (Merge) ---

if not all_pollutant_dfs:
    print("FEHLER: Keine Daten zum Zusammenführen vorhanden. Skript wird beendet.")
else:
    print("\n--- Führe alle Schadstoffe zu EINER Master-Datei zusammen ---")
    
    # Starte mit dem ersten DataFrame in der Liste
    master_df = all_pollutant_dfs[0]
    
    # Schleife durch alle ANDEREN DataFrames (ab dem zweiten)
    for i in range(1, len(all_pollutant_dfs)):
        # Führe sie nacheinander zusammen, basierend auf 'Datum' und 'Stations-Code'
        # 'how=outer' stellt sicher, dass keine Daten verloren gehen.
        master_df = pd.merge(master_df, all_pollutant_dfs[i], 
                             on=['Datum', 'Stations-Code'], 
                             how='outer')
                             
    print(f"Master-Datei erstellt. Form (Zeilen, Spalten): {master_df.shape}")

    # --- 4. Stations-Metadaten Hinzufügen ---
    if stations_info_df is not None:
        print("Füge Stations-Metadaten hinzu...")
        # 'how=left' behält alle Messdaten, auch wenn eine Station in den Metadaten fehlt
        final_master_df = pd.merge(master_df, stations_info_df, 
                                   on='Stations-Code', 
                                   how='left')
        print("Metadaten erfolgreich hinzugefügt.")
    else:
        print("WARNUNG: Keine Metadaten zum Hinzufügen vorhanden.")
        final_master_df = master_df # Nimm einfach den Master-DF

    # --- 5. Finales Cleaning & Speichern ---
    
    # Konvertiere Datum in ein echtes Datumsobjekt (wichtig für Aaron!)
    try:
        final_master_df['Datum'] = pd.to_datetime(final_master_df['Datum'], format='%d.%m.%Y')
    except Exception as e:
        print(f"Warnung: Datum konnte nicht konvertiert werden: {e}")

    # (Optional, aber SEHR empfohlen) Erstelle die Zeit-Features für dein Team
    final_master_df['Jahr'] = final_master_df['Datum'].dt.year
    final_master_df['Monat'] = final_master_df['Datum'].dt.month
    final_master_df['Wochentag'] = final_master_df['Datum'].dt.dayofweek

    # Speichere die fertige Master-Datei
    output_filename = "master_TAGESWERTE_2020-2025.csv"
    final_master_df.to_csv(output_filename, index=False, sep=';')
    
    print(f"\n🎉 ERFOLG! Deine Master-Datei wurde als '{output_filename}' gespeichert.")
    print("Diese Datei kannst du jetzt an Aaron und Hamdi schicken.")