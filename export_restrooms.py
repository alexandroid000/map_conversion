# Alexandra Nilles
# May 2026

import geopandas as gpd

# read shapefile
data_in = gpd.read_file("./ExportedRestrooms.shp")
data_in = data_in.to_crs(epsg=4326) # convert to lat, long
data_in.fillna(" ", inplace=True) # fill in NaN with empty string

# for exploring data categories
#for c in data_in.columns:
#    print(c)
#    print(data_in[c].unique())
#    print('\n')

latlong = data_in["geometry"].get_coordinates()
data_in["Longitude"] = latlong.x
data_in["Latitude"] = latlong.y
data_in = data_in.astype(str) # convert to string
latlong = (data_in[["Latitude","Longitude"]]).agg(",".join, axis=1)

# directly rename some data fields from ESRI to Concept3D format
direct_map = {"name":"Title" # building
             ,"label":"Labels" # size of bathroom: small / regular / NA
             ,"rr_locatio":"Keywords" # room number; keywords will be searchable
             ,"acc_rr":"Category 1" # accessible or gn+accessible
             }

data_out = data_in[direct_map.keys()].copy()
data_out.rename(columns=direct_map, inplace=True)
data_out["Location"] = latlong

# merge multiple old categories into the description field, to be user-facing
# TODO: clean up (preprocess each category before merging)
# "label": restroom size
# "acc_2": text description of restroom location and/or features
# "Note": more text descriptions of restroom location and/or features
# "ADAComplia": partial categorization into compliant / partially compliant / out of compliance
merge_map = {"Description":["acc_2","Note","ADAComplia","label"]}

columns_to_combine = data_in[merge_map["Description"]]
columns_to_combine.fillna(" ", inplace=True) # fill in NaN with empty string

data_out["Description"] = columns_to_combine.agg(". ".join, axis=1)
data_out["Description"] = data_out["Description"].str.replace(".  .", ".")
#print(data_out)

data_out.to_csv("Restrooms_for_Concept3D.csv", index=False)
