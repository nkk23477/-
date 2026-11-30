# Religion map: Europe + Caucasus

OpenStreetMap places of worship (`amenity=place_of_worship` with a `religion` tag), grouped into
0.25° squares, coloured by the most common religion and sized by the number of places.

```
pip install matplotlib pyproj
npm pack world-atlas@2.0.2 && tar xzf world-atlas-2.0.2.tgz     # country outlines
python3 fetch.py data                                            # needs overpass-api.de
python3 plot.py data package/countries-50m.json europe_religion.png religion
python3 plot.py data package/countries-50m.json europe_denomination.png denomination
```
