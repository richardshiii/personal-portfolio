-- 03_reference_tables.sql
-- Small hand-maintained lookup tables.

------------------------------------------------------------------------
-- 1. US states with Census Bureau regions (used to group the map)
------------------------------------------------------------------------
CREATE TABLE ref.states (
    state        char(2) PRIMARY KEY,
    state_name   text NOT NULL,
    census_region text NOT NULL
);

INSERT INTO ref.states VALUES
('AL','Alabama','South'),('AK','Alaska','West'),('AZ','Arizona','West'),
('AR','Arkansas','South'),('CA','California','West'),('CO','Colorado','West'),
('CT','Connecticut','Northeast'),('DE','Delaware','South'),('DC','District of Columbia','South'),
('FL','Florida','South'),('GA','Georgia','South'),('HI','Hawaii','West'),
('ID','Idaho','West'),('IL','Illinois','Midwest'),('IN','Indiana','Midwest'),
('IA','Iowa','Midwest'),('KS','Kansas','Midwest'),('KY','Kentucky','South'),
('LA','Louisiana','South'),('ME','Maine','Northeast'),('MD','Maryland','South'),
('MA','Massachusetts','Northeast'),('MI','Michigan','Midwest'),('MN','Minnesota','Midwest'),
('MS','Mississippi','South'),('MO','Missouri','Midwest'),('MT','Montana','West'),
('NE','Nebraska','Midwest'),('NV','Nevada','West'),('NH','New Hampshire','Northeast'),
('NJ','New Jersey','Northeast'),('NM','New Mexico','West'),('NY','New York','Northeast'),
('NC','North Carolina','South'),('ND','North Dakota','Midwest'),('OH','Ohio','Midwest'),
('OK','Oklahoma','South'),('OR','Oregon','West'),('PA','Pennsylvania','Northeast'),
('RI','Rhode Island','Northeast'),('SC','South Carolina','South'),('SD','South Dakota','Midwest'),
('TN','Tennessee','South'),('TX','Texas','South'),('UT','Utah','West'),
('VT','Vermont','Northeast'),('VA','Virginia','South'),('WA','Washington','West'),
('WV','West Virginia','South'),('WI','Wisconsin','Midwest'),('WY','Wyoming','West');

------------------------------------------------------------------------
-- 2. Model-name rules
-- Craigslist "model" is free text typed by the seller: "f-150 xlt",
-- "f150 supercrew", "silverad0", "grand cherokee laredo 4x4".
-- Rules map that text to a model family. They are tried in priority
-- order; the first match wins. model_family is a regex replacement, so a
-- rule like '^(\d)\d{2}' -> '\1 series' turns BMW "328i" into "3 series". Text with no rule falls back to its first
-- word (see 04_clean.sql), and 05_data_quality_checks.sql reports how much
-- of the data the rules cover.
------------------------------------------------------------------------
CREATE TABLE ref.model_family_rules (
    priority      int  PRIMARY KEY,
    manufacturer  text,          -- NULL = any manufacturer
    pattern       text NOT NULL, -- POSIX regex, matched against the cleaned model text
    model_family  text NOT NULL  -- replacement text; \1 refers to the first (...) group
);

INSERT INTO ref.model_family_rules (priority, manufacturer, pattern, model_family) VALUES
-- Ford F-series: f150, f 150, f-150, f-150xlt, f150sd ...
(10, 'ford', '^f[- ]?150',                     'f-150'),
(11, 'ford', '^f[- ]?250|^f[- ]?super ?duty',  'f-250 super duty'),
(12, 'ford', '^f[- ]?350',                     'f-350 super duty'),
(13, 'ford', '^f[- ]?450|^f[- ]?550',          'f-450/550'),
(14, 'ford', '^(e|econoline)[- ]?\d{3}|^econoline|^e-series', 'e-series van'),
(15, 'ford', '^transit[- ]?connect',           'transit connect'),
(16, 'ford', '^transit',                       'transit'),
(17, 'ford', '^mustang',                       'mustang'),
(18, 'ford', '^crown',                         'crown victoria'),
-- GM trucks: silverado 1500, silverad0, c/k ...
(20, 'chevrolet', '^silverad[o0]? ?(1500|ld)?$|^silverad[o0]? (1500|ld|lt|ltz|lt1|custom|rst|work|crew|double|z71|4x4|high)', 'silverado 1500'),
(21, 'chevrolet', '^silverad[o0]? ?(2500|3500)|^silverado hd', 'silverado 2500/3500'),
(22, 'chevrolet', '^silverad[o0]',             'silverado 1500'),
(23, 'gmc',       '^sierra ?(2500|3500)|^sierra hd', 'sierra 2500/3500'),
(24, 'gmc',       '^sierra',                   'sierra 1500'),
(19, 'chevrolet', '^(c|k|ck)?1500',              'silverado 1500'),
(25, 'chevrolet', '^(c|k|ck)?(2500|3500)',       'silverado 2500/3500'),
(26, 'gmc',       '^(c|k)?1500',                 'sierra 1500'),
(27, 'gmc',       '^(c|k)?(2500|3500)',          'sierra 2500/3500'),
(28, 'chevrolet', '^express',                  'express van'),
(29, 'gmc',       '^savann?a',                 'savana van'),
(35, 'gmc',       '^yukon',                    'yukon'),
-- Ram trucks are listed under ram or dodge, often as just "1500"
(30, 'ram',   '^(ram )?1500',                  'ram 1500'),
(31, 'ram',   '^(ram )?(2500|3500)',           'ram 2500/3500'),
(32, 'dodge', '^ram ?1500',                    'ram 1500'),
(33, 'dodge', '^ram ?(2500|3500)',             'ram 2500/3500'),
(34, 'ram',   '^promaster',                    'promaster'),
-- multi-word nameplates that would break on a first-word fallback
(40, 'jeep',      '^grand cherokee',           'grand cherokee'),
(41, 'jeep',      '^(wrangler|jk|jl)',         'wrangler'),
(42, 'dodge',     '^grand caravan',            'grand caravan'),
(43, 'chrysler',  '^town',                     'town & country'),
(44, 'hyundai',   '^santa ?fe',                'santa fe'),
(45, 'toyota',    '^land ?cruiser',            'land cruiser'),
(46, 'toyota',    '^4 ?runner',                '4runner'),
(47, 'toyota',    '^rav ?4',                   'rav4'),
(48, 'toyota',    '^prius',                    'prius'),
(49, 'honda',     '^cr[- ]?v',                 'cr-v'),
(50, 'honda',     '^hr[- ]?v',                 'hr-v'),
(51, 'mazda',     '^(mazda ?)?cx[- ]?5',       'cx-5'),
(52, 'mazda',     '^(mazda ?)?3\y|^mazda3',    'mazda3'),
(53, 'mazda',     '^(mazda ?)?6\y|^mazda6',    'mazda6'),
(54, 'mazda',     '^(mx[- ]?5|miata)',         'mx-5 miata'),
(55, 'tesla',     '^model ?(s|3|x|y)\y',       'model \1'),   
(56, 'land rover','^range ?rover sport',       'range rover sport'),
(57, 'land rover','^range ?rover',             'range rover'),
(58, 'rover',     '^range ?rover sport',       'range rover sport'),
(59, 'rover',     '^range ?rover',             'range rover'),
(60, 'chevrolet', '^monte',                    'monte carlo'),
(61, 'chevrolet', '^corvette|^vette',          'corvette'),
(62, 'chevrolet', '^camaro',                   'camaro'),
(63, 'mercedes-benz', '^([a-z]{1,3}) ?-?class','\1-class'),   
(64, 'mercedes-benz', '^([cesg]|gl[a-z]?|ml|cla|clk|sl[ck]?) ?\d{2,3}', '\1-class'),
(65, 'bmw',       '^(\d)\d{2}[a-z]{0,3}\y',    '\1 series'),  
(66, 'bmw',       '^(\d) ?-?series',             '\1 series'),
(67, 'bmw',       '^x(\d)',                    'x\1'),
(68, 'nissan',    '^frontier',                 'frontier'),
(69, 'nissan',    '^titan',                    'titan'),
(70, 'volkswagen','^(jetta|passat|golf|beetle|tiguan|atlas)', '\1'),
(71, 'lexus',     '^(rx|es|is|gx|lx|nx|gs) ?\d*', '\1'),
(72, 'acura',     '^(mdx|rdx|tlx|tl|tsx|ilx)', '\1'),
(73, 'infiniti',  '^(g\d{2}|q\d{2}|qx\d{2}|fx\d{2})', '\1');
