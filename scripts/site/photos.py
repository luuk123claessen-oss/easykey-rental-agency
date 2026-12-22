"""Photos: name -> (Pexels id, photographer, English alt, Dutch alt). Served from /img/.
Ids from 900001 are Wikimedia Commons files, with file name, licence and focus point as a fifth item.
Rule from the owner: no people in any photo, not even in the background."""
PHOTOS = {
 'hero': (30667826, 'Jan van der Wolf', 'Dutch houses reflected in a canal on a clear day', 'Nederlandse huizen langs een gracht op een heldere dag'),
 'living': (19866404, 'Lisa Anna', 'A bright living room with a sofa, high windows and a wooden floor', 'Een lichte woonkamer met een bank, hoge ramen en een houten vloer'),
 'interior': (19955705, 'Alex Tyson', 'A modern living room with a dining table and large windows', 'Een moderne woonkamer met een eettafel en grote ramen'),
 'kitchen': (6920452, 'Max Vakhtbovycn', 'A modern white kitchen with a breakfast bar', 'Een moderne witte keuken met een bar'),
 'viewing': (8146147, 'Max Vakhtbovycn', 'A bright empty apartment with large windows and a wooden floor', 'Een licht, leeg appartement met grote ramen en een houten vloer'),
 'talk': (4985341, 'Anna Tarazevich', 'A light meeting room with a long wooden table', 'Een lichte vergaderruimte met een lange houten tafel'),
 'advice': (20140692, 'Merve', 'The front of Dutch town houses behind an old tree', 'De gevels van Nederlandse herenhuizen achter een oude boom'),
 'moving': (7533919, 'Max Vakhtbovycn', 'A sunny kitchen with a dining table and large windows', 'Een zonnige keuken met een eettafel en grote ramen'),
 'sign': (4968571, 'Karola G', 'A contract with a pen on a dark table', 'Een contract met een pen op een donkere tafel'),
 'keys': (279810, 'Pixabay', 'A key in the lock of a front door', 'Een sleutel in het slot van een voordeur'),
 'keys2': (16945272, 'Jan van der Wolf', 'Four green front doors in a Dutch brick facade', 'Vier groene voordeuren in een Nederlandse bakstenen gevel'),
 'students': (20390785, 'Paul Seling', 'A light student room with a bed, a desk and a world map', 'Een lichte studentenkamer met een bed, een bureau en een wereldkaart'),
 'professionals': (41387389, 'Mateusz Pielech', 'A compact apartment with a dining table and blue curtains', 'Een compact appartement met een eettafel en blauwe gordijnen'),
 'expats': (19857234, 'Lisa Anna', 'A furnished studio with a bed, books and a dining table', 'Een gemeubileerde studio met een bed, boeken en een eettafel'),
 'packing': (28898840, 'Algrey', 'A leather suitcase in a sunny bedroom', 'Een leren koffer in een zonnige slaapkamer'),
 'office': (29277930, 'Jakub Zerdzicki', 'A meeting table with light blue chairs', 'Een vergadertafel met lichtblauwe stoelen'),
 'contract': (792034, 'Eye4dtail', 'A bunch of keys in an open door', 'Een sleutelbos in een open deur'),
 'papers': (7857567, 'Kampus Production', 'Papers, a clipboard and a laptop on a wooden table', 'Papieren, een klembord en een laptop op een houten tafel'),
 'empty': (8146156, 'Max Vakhtbovycn', 'An empty room with a wooden floor and sunlight', 'Een lege kamer met een houten vloer en zonlicht'),
 'boxes': (5482134, 'Anastasia Shuraeva', 'Moving boxes and a plant in a new home', 'Verhuisdozen en een plant in een nieuw huis'),
 'c-groningen': (5839337, 'Jaap Urban', 'The Martinitoren above the rooftops of Groningen', 'De Martinitoren boven de daken van Groningen'),
 'c-leeuwarden': (29308615, 'Eva Zwaan', 'A Gothic church in the centre of Leeuwarden', 'Een gotische kerk in de binnenstad van Leeuwarden'),
 'c-zwolle': (11155970, 'Bart Ros', 'The railway station of Zwolle', 'Het station van Zwolle'),
 'c-haarlem': (26125352, 'Oliver S', 'Boats and houses along the water in Haarlem', 'Boten en huizen langs het water in Haarlem'),
 'c-leiden': (30711743, 'Jan van der Wolf', 'A drawbridge over the water in Leiden', 'Een ophaalbrug over het water in Leiden'),
 'c-amsterdam': (29080478, 'Maryia Babuchenka', 'A row of canal houses in Amsterdam', 'Een rij grachtenpanden in Amsterdam'),
 'c-utrecht': (32348114, 'Martijn Stoof', 'The Dom tower in Utrecht', 'De Domtoren in Utrecht'),
 'c-the-hague': (40038212, 'Lajos Kristóf Kántor', 'The Mauritshuis and the skyline of The Hague', 'Het Mauritshuis en de skyline van Den Haag'),
 'c-delft': (17177859, 'Sonny Vermeer', 'The Oostpoort reflected in the water in Delft', 'De Oostpoort weerspiegeld in het water in Delft'),
 'c-rotterdam': (12897131, 'Ton Liendo', 'The Erasmus Bridge in Rotterdam', 'De Erasmusbrug in Rotterdam'),
 'c-arnhem': (11702819, 'Bart Ros', 'Arnhem Centraal station at sunset', 'Station Arnhem Centraal bij zonsondergang'),
 'c-nijmegen': (18616115, 'Samer Daboul', 'The Waal bridge in Nijmegen', 'De Waalbrug in Nijmegen'),
 'c-eindhoven': (38725813, 'Jan van der Wolf', 'The glass Blob building in Eindhoven', 'De glazen Blob in Eindhoven'),
}

def _c(file, lic, **k): return dict(file=file, lic=lic, **k)
PHOTOS.update({
 'c-maastricht': (900001, 'Waltie', 'The river Maas and the old town of Maastricht', 'De Maas en de oude stad van Maastricht', _c('Sint-Servaasbrug Maastricht Maas.jpg', 'CC BY-SA 4.0', fx=.9, fy=.45)),
 'c-s-hertogenbosch': (900002, 'Zairon', 'Historic boats and houses along the harbour of ’s-Hertogenbosch', 'Historische boten en huizen langs de haven van ’s-Hertogenbosch', _c("'s-Hertogenbosch Binnendieze 01.jpg", 'CC BY-SA 4.0')),
 'c-breda': (900003, 'Velvet', 'The Spanjaardsgat, the old water gate of Breda', 'Het Spanjaardsgat, de oude waterpoort van Breda', _c('Breda Spanjaardsgat spinola.jpg', 'CC BY-SA 4.0', fx=.35)),
 'c-tilburg': (900004, 'Gijs Franken', 'The skyline of Tilburg on a clear day', 'De skyline van Tilburg op een heldere dag', _c('Skyline of Tilburg.jpg', 'CC BY-SA 4.0', fx=.35)),
 'c-enschede': (900005, 'Kleuske', 'The towers of Enschede above the rooftops', 'De torens van Enschede boven de daken', _c('Enschede, binnenstad.jpg', 'CC BY-SA 3.0', fx=.62)),
})

# Homepage film: short shots, in this order. Drone footage is sped up; "at" is the start in seconds.
_nij = dict(kind='commons', file='Drone video Nijmegen.webm', by='OutofSight', lic='CC BY 3.0', crop='crop=iw:ih*0.80')
_hin = dict(kind='commons', file='216. Hindeloopen 05-09-2016.webm', by='FreKoMovie', lic='CC BY 3.0')
_med = dict(kind='commons', file='Medemblik van boven.webm', by='Medemblik Praat', lic='CC BY 3.0', crop='crop=iw*0.84:ih*0.84:0:ih*0.16')
_kit = dict(kind='url', file='https://assets.mixkit.co/videos/43033/43033-720.mp4', by='Mixkit', lic='Mixkit Stock Video Free License')
def _p(photo, sec=.8, **k): return dict(kind='photo', photo=photo, sec=sec, **k)
FILM = [_p('hero', .9), dict(_nij, at=82, speed=3.5, sec=1.2), _p('living'), dict(_hin, at=52, speed=5, sec=1.3), _p('keys', .7), _p('c-rotterdam'),
        _p('moving'), dict(_med, at=17, speed=5, sec=1.2), _p('interior'), dict(_kit, at=3, speed=2, sec=.9), _p('c-groningen'), dict(_nij, at=222, speed=3.5, sec=1.1), _p('keys2', .8)]
