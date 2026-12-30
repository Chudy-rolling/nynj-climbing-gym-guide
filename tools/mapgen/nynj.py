"""Everything about the NYNJ map that is not geometry code. For a new city, copy this file and change the values."""
# Web Mercator: x = A + S * radians(lng), y = B - S * ln(tan(pi/4 + radians(lat)/2)); then moved by (OX, OY) and scaled by 100.
A, B, S = 32390.80887188096, 32539.903869799116, 10138.255850307014
OX, OY = 19183.18, 24508.54
# View name: x, y, width, height in map units, before scaling. "all" is what the page opens with; the others are region codes in gyms.json.
VIEWS = {
    "all": [19183.18 - 0.05 * 229.37, 24508.54 - 0.025 * 190.1, 229.37 * 1.05, 190.1 * 1.05],
    "NY": [19289.77, 24612.6 - 0.08 * 38.13, 46.01 * 1.08, 38.13 * 1.08],
    "NJ": [19184.84 - 0.05 * 189.35, 24518.79 - 0.025 * 156.94, 189.35 * 1.05, 156.94 * 1.05]}
# This region's gyms sit too close together outside their own view: there they become one numbered circle.
CLUSTER = "NY"
# A label pushed further than this from the real place (miles) is left out: no name is better than a wrong one. b borough, h town or neighborhood, p park.
MAX_OFF = {"all": {"h": 6, "b": 8, "p": 6}, "NY": {"h": 1.2, "b": 3, "p": 1.35}, "NJ": {"h": 3, "b": 4, "p": 3}}
# Parks as (lat, lng) corners.
PARKS={
 "Central Park":[(40.7679,-73.9815),(40.7644,-73.9731),(40.7968,-73.9493),(40.8005,-73.9582)],
 "Prospect Park":[(40.6735,-73.9705),(40.6690,-73.9650),(40.6590,-73.9625),(40.6510,-73.9630),(40.6500,-73.9690),(40.6560,-73.9750),(40.6640,-73.9745),(40.6700,-73.9730)],
 "Flushing Meadows":[(40.7480,-73.8450),(40.7470,-73.8350),(40.7370,-73.8290),(40.7250,-73.8300),(40.7240,-73.8400),(40.7340,-73.8470)],
}
# Labels: name, lat, lng, kind (b borough, h town or neighborhood, r region, w water, p park).
LABELS={
'all':[("New Jersey",40.98,-74.42,'r'),("Westchester",41.16,-73.78,'r'),("Connecticut",41.22,-73.42,'r'),("Long Island",40.78,-73.46,'r'),("Staten Island",40.575,-74.15,'h'),
       ("Hudson River",41.10,-73.97,'w'),("Long Island Sound",41.02,-73.56,'w'),("Atlantic Ocean",40.50,-73.78,'w'),
       ("Paterson",40.9168,-74.1718,'h'),("Morristown",40.7968,-74.4815,'h'),("White Plains",41.034,-73.7629,'h'),("Yonkers",40.9312,-73.8987,'h')],
'NY':[("Manhattan",40.7575,-73.9870,'b'),("Brooklyn",40.6560,-73.9500,'b'),("Queens",40.7400,-73.8250,'b'),("Bronx",40.8300,-73.8560,'b'),
      ("Harlem",40.8010,-73.9370,'h'),("Upper East Side",40.7700,-73.9560,'h'),("Midtown",40.7540,-73.9840,'h'),("Chelsea",40.7440,-74.0010,'h'),("Lower East Side",40.7150,-73.9830,'h'),
      ("Financial District",40.7075,-74.0100,'h'),("Williamsburg",40.7120,-73.9570,'h'),("Greenpoint",40.7310,-73.9540,'h'),("Bushwick",40.6980,-73.9210,'h'),("Downtown Brooklyn",40.6930,-73.9850,'h'),
      ("Park Slope",40.6700,-73.9800,'h'),("Long Island City",40.7500,-73.9400,'h'),("Astoria",40.7700,-73.9250,'h'),("Hoboken",40.7440,-74.0320,'h'),("Jersey City",40.7180,-74.0600,'h'),
      ("Central Park",40.7840,-73.9650,'p'),("Prospect Park",40.6610,-73.9690,'p'),
      ("Hudson River",40.7650,-74.0330,'w'),("East River",40.7340,-73.9680,'w'),("Upper Bay",40.6700,-74.0420,'w'),("Harlem River",40.8250,-73.9330,'w')],
'NJ':[("Paterson",40.9168,-74.1718,'h'),("Morristown",40.7968,-74.4815,'h'),("Paramus",40.9445,-74.0754,'h'),("Elizabeth",40.6640,-74.2107,'h'),("Summit",40.7155,-74.3646,'h'),("Jersey City",40.7180,-74.0600,'h'),("Bayonne",40.6687,-74.1143,'h'),("Wayne",40.9254,-74.2765,'h'),
      ("Manhattan",40.7700,-73.9700,'b'),("Brooklyn",40.6500,-73.9500,'b'),("Queens",40.7300,-73.8300,'b'),("Bronx",40.8500,-73.8600,'b'),("Staten Island",40.5800,-74.1500,'b'),("Yonkers",40.9312,-73.8987,'h'),("White Plains",41.034,-73.7629,'h'),
      ("Hudson River",41.0200,-73.9400,'w'),("Newark Bay",40.6930,-74.1330,'w'),("Long Island Sound",40.9300,-73.7300,'w')]}
