# Query results

Output of `sql/07_business_questions.sql`, run on 2026-12-03 against 42160 raw listings.
Prices are Craigslist asking prices, not sale prices.

```

== Q1. Which states have the most listings, and is the same car dearer there? ==
  state_name  | census_region | listings | pct_of_us_listings | median_price | pct_pickup_truck | price_index 
--------------+---------------+----------+--------------------+--------------+------------------+-------------
 California   | West          |     3433 |              11.73 |        14600 |             14.9 |       1.035
 Florida      | South         |     1945 |               6.65 |        14488 |             16.3 |       0.968
 Texas        | South         |     1594 |               5.45 |        17990 |             19.8 |       0.959
 New York     | Northeast     |     1310 |               4.48 |        12595 |             15.1 |       0.936
 Michigan     | Midwest       |     1209 |               4.13 |        10995 |             13.0 |       0.910
 Ohio         | Midwest       |     1206 |               4.12 |       9999.5 |             11.9 |       0.926
 Oregon       | West          |      977 |               3.34 |        14999 |             24.0 |       1.148
 Washington   | West          |      956 |               3.27 |        22500 |             27.9 |       1.132
 Pennsylvania | Northeast     |      921 |               3.15 |         9500 |             11.5 |       0.984
 Colorado     | West          |      888 |               3.04 |        15542 |             18.8 |       1.026
(10 rows)


== Q1b. Most and least expensive states for the same car (states with 300+ listings) ==
  side   | state_name  | listings | price_index 
---------+-------------+----------+-------------
 highest | Oregon      |      977 |       1.148
 highest | Washington  |      956 |       1.132
 highest | Idaho       |      685 |       1.113
 highest | Montana     |      396 |       1.050
 highest | California  |     3433 |       1.035
 lowest  | New Jersey  |      728 |       0.900
 lowest  | Michigan    |     1209 |       0.910
 lowest  | Ohio        |     1206 |       0.926
 lowest  | New York    |     1310 |       0.936
 lowest  | Connecticut |      376 |       0.938
(10 rows)


== Q2. What are the 15 most-listed models, and their typical price, age and miles? ==
 supply_rank | manufacturer |    model_family     |  body_group  | listings | median_price | median_age_years | median_miles 
-------------+--------------+---------------------+--------------+----------+--------------+------------------+--------------
           1 | ford         | f-150               | pickup/truck |     1131 |        22999 |                7 |       105848
           2 | chevrolet    | silverado 1500      | pickup/truck |      919 |        23995 |                8 |       107597
           3 | ram          | ram 1500            | pickup/truck |      598 |        26945 |                6 |      81671.5
           4 | jeep         | wrangler            | suv          |      526 |      24999.5 |                8 |        79967
           5 | honda        | civic               | car          |      466 |       7997.5 |                9 |       112198
           6 | ford         | f-250 super duty    | pickup/truck |      444 |        25945 |                9 |       135000
           7 | honda        | accord              | car          |      431 |         7900 |               11 |       126400
           8 | ram          | ram 2500/3500       | pickup/truck |      418 |        34998 |                7 |       120418
           9 | toyota       | camry               | car          |      413 |         7995 |               11 |       120695
          10 | gmc          | sierra 1500         | pickup/truck |      385 |        27000 |                7 |        95000
          11 | toyota       | tacoma              | pickup/truck |      366 |        24993 |                8 |      88453.5
          12 | chevrolet    | silverado 2500/3500 | pickup/truck |      341 |        28975 |                8 |       120608
          13 | ford         | f-350 super duty    | pickup/truck |      329 |        28900 |                9 |       125152
          14 | ford         | escape              | suv          |      323 |        11000 |                7 |        94461
          15 | ford         | explorer            | suv          |      317 |        14999 |                8 |       108631
(15 rows)


== Q2b. Share of listings by body type in each region ==
 census_region | pct_pickup_truck | pct_suv | pct_car | pct_van 
---------------+------------------+---------+---------+---------
 West          |             20.3 |    20.2 |    34.8 |     2.8
 South         |             15.9 |    18.6 |    35.0 |     3.9
 Midwest       |             15.1 |    20.3 |    29.5 |     3.8
 Northeast     |             13.5 |    20.2 |    36.8 |     3.3
(4 rows)


== Q3. Which brands lose value slowest? (% price change per year of age, cars 1-15 years old) ==
 manufacturer  | listings | median_price | pct_price_change_per_year | r_squared 
---------------+----------+--------------+---------------------------+-----------
 ram           |     1015 |        31999 |                      -8.3 |      0.35
 mitsubishi    |      180 |        12993 |                      -9.8 |      0.42
 lexus         |      514 |        22590 |                     -10.6 |      0.61
 chevrolet     |     3070 |        16800 |                     -10.7 |      0.31
 jeep          |     1116 |        19989 |                     -10.8 |      0.45
 nissan        |     1315 |        10990 |                     -11.3 |      0.47
 honda         |     1416 |        10792 |                     -11.5 |      0.67
 toyota        |     2084 |        14999 |                     -11.6 |      0.53
 gmc           |      925 |        25000 |                     -11.8 |      0.55
 ford          |     4156 |        18950 |                     -11.9 |      0.41
 infiniti      |      302 |        19995 |                     -11.9 |      0.62
 subaru        |      679 |        12901 |                     -12.0 |      0.64
 acura         |      331 |        16995 |                     -12.3 |      0.83
 buick         |      308 |        12976 |                     -12.6 |      0.57
 bmw           |      925 |        17999 |                     -12.6 |      0.59
 mercedes-benz |      714 |      20975.5 |                     -12.8 |      0.55
 cadillac      |      401 |        18999 |                     -12.9 |      0.62
 audi          |      486 |      21865.5 |                     -13.1 |      0.55
 hyundai       |      795 |        10999 |                     -13.1 |      0.64
 volkswagen    |      580 |        12325 |                     -13.1 |      0.67
 kia           |      596 |        11200 |                     -13.2 |      0.58
 mazda         |      379 |        10495 |                     -13.4 |      0.71
 lincoln       |      246 |      19526.5 |                     -13.4 |      0.74
 chrysler      |      391 |         8995 |                     -13.6 |      0.63
 dodge         |      779 |        12995 |                     -14.1 |      0.54
 volvo         |      198 |        13500 |                     -15.1 |      0.75
(26 rows)


== Q3b. Slowest- and fastest-depreciating of the 25 most-listed models ==
  side   | manufacturer |    model_family     |  body_group  | listings | pct_price_change_per_year 
---------+--------------+---------------------+--------------+----------+---------------------------
 slowest | toyota       | tacoma              | pickup/truck |      305 |                      -7.8
 slowest | jeep         | wrangler            | suv          |      443 |                      -7.9
 slowest | ram          | ram 2500/3500       | pickup/truck |      334 |                      -8.1
 slowest | chevrolet    | silverado 2500/3500 | pickup/truck |      293 |                      -8.5
 slowest | toyota       | tundra              | pickup/truck |      198 |                      -8.9
 fastest | ford         | explorer            | suv          |      253 |                     -13.8
 fastest | jeep         | grand cherokee      | suv          |      239 |                     -13.4
 fastest | ford         | focus               | car          |      240 |                     -13.2
 fastest | ford         | fusion              | car          |      266 |                     -12.5
 fastest | ford         | escape              | suv          |      301 |                     -12.2
(10 rows)


== Q3c. Value at 5 vs 10 years for the top models (median asking price) ==
 manufacturer |    model_family     | price_at_5_years | price_at_10_years | pct_kept_from_5_to_10 
--------------+---------------------+------------------+-------------------+-----------------------
 ford         | f-350 super duty    |            40000 |             29999 |                    75
 jeep         | wrangler            |            30295 |             21225 |                    70
 ford         | mustang             |            22393 |             15241 |                    68
 ford         | f-250 super duty    |            37995 |             24995 |                    66
 nissan       | altima              |            10299 |              6500 |                    63
 chevrolet    | silverado 2500/3500 |            39598 |             24900 |                    63
 toyota       | corolla             |            12200 |              7500 |                    61
 ram          | ram 1500            |            27250 |             16250 |                    60
 toyota       | tacoma              |            29918 |           17947.5 |                    60
 ram          | ram 2500/3500       |            47465 |             26997 |                    57
 ford         | fusion              |            12995 |            7247.5 |                    56
 chevrolet    | silverado 1500      |            30989 |             16995 |                    55
 honda        | cr-v                |            17693 |              9700 |                    55
 honda        | civic               |            14795 |              7988 |                    54
 ford         | f-150               |            30998 |             16490 |                    53
 toyota       | camry               |            15222 |            7937.5 |                    52
 toyota       | tundra              |          32992.5 |           17099.5 |                    52
 chevrolet    | equinox             |            13813 |              6999 |                    51
 jeep         | grand cherokee      |            26168 |             12999 |                    50
 bmw          | 3 series            |            21500 |             10495 |                    49
 gmc          | sierra 1500         |          36638.5 |             16997 |                    46
 ford         | explorer            |            19998 |              8995 |                    45
 ford         | escape              |            15500 |              6949 |                    45
 honda        | accord              |            19488 |              8795 |                    45
 ford         | focus               |          10908.5 |              4795 |                    44
(25 rows)


== Q4. What do title, condition, mileage and seller type do to price? (1.00 = same as peers) ==
    factor    |      level       | listings | price_vs_peers | pct_vs_peers 
--------------+------------------+----------+----------------+--------------
 condition    | like new         |     1080 |          1.002 |          0.2
 condition    | excellent        |     4790 |          0.985 |         -1.5
 condition    | good             |     4241 |          0.973 |         -2.7
 condition    | new              |       37 |          0.968 |         -3.2
 condition    | fair             |      128 |          0.605 |        -39.5
 mileage      | 1 Under 50K mi   |     5040 |          1.065 |          6.5
 mileage      | 2 50K-100K mi    |     5040 |          1.046 |          4.6
 mileage      | 3 100K-150K mi   |     4708 |          0.959 |         -4.1
 mileage      | 4 150K mi and up |     3165 |          0.839 |        -16.1
 title status | clean            |    16861 |          0.996 |         -0.4
 title status | lien             |      106 |          0.973 |         -2.7
 title status | rebuilt          |      427 |          0.832 |        -16.8
 title status | salvage          |      197 |          0.748 |        -25.2
(13 rows)


== Q5. Top 5 models in each census region ==
 census_region | rank_in_region | manufacturer |   model_family   | listings | pct_of_region | median_price 
---------------+----------------+--------------+------------------+----------+---------------+--------------
 Midwest       |              1 | ford         | f-150            |      287 |          4.34 |        19500
 Midwest       |              2 | chevrolet    | silverado 1500   |      265 |          4.00 |        18988
 Midwest       |              3 | ram          | ram 1500         |      133 |          2.01 |        24640
 Midwest       |              4 | ford         | escape           |      117 |          1.77 |        10995
 Midwest       |              5 | jeep         | wrangler         |      108 |          1.63 |        23825
 Northeast     |              1 | ford         | f-150            |      104 |          2.21 |      17947.5
 Northeast     |              2 | chevrolet    | silverado 1500   |      104 |          2.21 |        15995
 Northeast     |              3 | honda        | civic            |       96 |          2.04 |         6725
 Northeast     |              4 | jeep         | wrangler         |       92 |          1.96 |      20972.5
 Northeast     |              5 | honda        | accord           |       85 |          1.81 |         7500
 South         |              1 | ford         | f-150            |      373 |          4.23 |        23885
 South         |              2 | chevrolet    | silverado 1500   |      274 |          3.11 |      25968.5
 South         |              3 | ford         | f-250 super duty |      194 |          2.20 |      29699.5
 South         |              4 | jeep         | wrangler         |      163 |          1.85 |        25995
 South         |              5 | toyota       | camry            |      152 |          1.73 |         8900
 West          |              1 | ford         | f-150            |      367 |          4.02 |        27995
 West          |              2 | chevrolet    | silverado 1500   |      276 |          3.02 |        26897
 West          |              3 | ram          | ram 1500         |      247 |          2.71 |        31425
 West          |              4 | ram          | ram 2500/3500    |      176 |          1.93 |        38250
 West          |              5 | toyota       | tacoma           |      172 |          1.88 |      24992.5
(20 rows)


== Q6. Where to buy and where to sell: F-150 price index by state (states with 25+ F-150s) ==
   state_name   | listings | price_index | cheapest_rank 
----------------+----------+-------------+---------------
 Minnesota      |       33 |       0.851 |             1
 Michigan       |       62 |       0.853 |             2
 North Carolina |       28 |       0.904 |             3
 Ohio           |       32 |       0.911 |             4
 Iowa           |       35 |       0.931 |             5
 Wisconsin      |       31 |       0.943 |             6
 Texas          |       85 |       0.944 |             7
 Florida        |       98 |       0.953 |             8
 New York       |       26 |       0.955 |             9
 Virginia       |       25 |       0.956 |            10
 Idaho          |       48 |       1.113 |            11
 California     |       84 |       1.115 |            12
 Colorado       |       33 |       1.142 |            13
 Washington     |       49 |       1.145 |            14
 Oregon         |       49 |       1.218 |            15
(15 rows)

```
