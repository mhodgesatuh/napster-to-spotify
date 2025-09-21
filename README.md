# napster-to-spotify

There are two scripts, a bash shell script that will read each Napster playlist
text file and pass it to the Python script for processing. The Python script 
will parse the text file and create a CSV file that can be used by a service
like Soundiiz as a file upload to migrate your playlist to Spotify.

To keep things simple, copy the two scripts into the directory with the Napster
exported text files. The following command will create the corresponding set of
CSV files. Sort your directory by file type and you are ready for Soundiiz.

```
chmod +x napster_to_soundiiz_csv.py
chmod +x convert_all_playlists.sh
./convert_all_playlists.sh
```

Before:
```
Ottmar Liebert.txt
Nora Fischer.txt
```
After (sorted by file type):
```
Nora Fischer.csv
Ottmar Liebert.csv
Nora Fischer.txt
Ottmar Liebert.txt
```
