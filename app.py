import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from io import StringIO

st.set_page_config(page_title="Karnataka Post Tracker", page_icon="📮", layout="wide")

# ---------- ALL KARNATAKA POST OFFICES (pin code data kept inside this file) ----------
# To add more post offices later, add new lines at the end of this table
# (same order: State,District,Taluk,PIN_Code,Post_Office_Name,Office_Type,Post_Office_Address).
POST_OFFICE_DATA = '''
State,District,Taluk,PIN_Code,Post_Office_Name,Office_Type,Post_Office_Address
Karnataka,Bagalkot,Bagalkot,587101,Bagalkot HO,Head Post Office,"Station Road, Bagalkot, Karnataka - 587101"
Karnataka,Bagalkot,Badami,587201,Badami SO,Sub Post Office,"Station Road, Badami, Bagalkot, Karnataka - 587201"
Karnataka,Bagalkot,Bilagi,587116,Bilagi SO,Sub Post Office,"Main Road, Bilagi, Bagalkot, Karnataka - 587116"
Karnataka,Bagalkot,Hunagund,587118,Hunagund SO,Sub Post Office,"Bazar Road, Hunagund, Bagalkot, Karnataka - 587118"
Karnataka,Bagalkot,Ilkal,587125,Ilkal SO,Sub Post Office,"Main Road, Ilkal, Bagalkot, Karnataka - 587125"
Karnataka,Bagalkot,Jamkhandi,587301,Jamkhandi HO,Head Post Office,"Kacheri Road, Jamkhandi, Bagalkot, Karnataka - 587301"
Karnataka,Bagalkot,Mudhol,587313,Mudhol SO,Sub Post Office,"Main Road, Mudhol, Bagalkot, Karnataka - 587313"
Karnataka,Bagalkot,Rabkavi Banhatti,587314,Rabkavi SO,Sub Post Office,"Main Road, Rabkavi Banhatti, Bagalkot, Karnataka - 587314"
Karnataka,Bagalkot,Guledgudda,587203,Guledgudda SO,Sub Post Office,"Bazar Street, Guledgudda, Bagalkot, Karnataka - 587203"
Karnataka,Ballari,Ballari,583101,Ballari HO,Head Post Office,"Station Road, Ballari, Karnataka - 583101"
Karnataka,Ballari,Kampli,583132,Kampli SO,Sub Post Office,"Main Bazar, Kampli, Ballari, Karnataka - 583132"
Karnataka,Ballari,Kurugodu,583116,Kurugodu SO,Sub Post Office,"Main Road, Kurugodu, Ballari, Karnataka - 583116"
Karnataka,Ballari,Sandur,583119,Sandur SO,Sub Post Office,"Palace Road, Sandur, Ballari, Karnataka - 583119"
Karnataka,Ballari,Siruguppa,583121,Siruguppa SO,Sub Post Office,"Main Road, Siruguppa, Ballari, Karnataka - 583121"
Karnataka,Belagavi,Belagavi,590001,Belagavi HO,Head Post Office,"Station Road, Camp, Belagavi, Karnataka - 590001"
Karnataka,Belagavi,Athani,591304,Athani SO,Sub Post Office,"Shaniwar Peth, Athani, Belagavi, Karnataka - 591304"
Karnataka,Belagavi,Bailhongal,591102,Bailhongal HO,Head Post Office,"Bazar Road, Bailhongal, Belagavi, Karnataka - 591102"
Karnataka,Belagavi,Chikkodi,591201,Chikkodi HO,Head Post Office,"Kacheri Road, Chikkodi, Belagavi, Karnataka - 591201"
Karnataka,Belagavi,Gokak,591307,Gokak HO,Head Post Office,"Raviwar Peth, Gokak, Belagavi, Karnataka - 591307"
Karnataka,Belagavi,Hukkeri,591309,Hukkeri SO,Sub Post Office,"Main Road, Hukkeri, Belagavi, Karnataka - 591309"
Karnataka,Belagavi,Khanapur,591302,Khanapur SO,Sub Post Office,"Station Road, Khanapur, Belagavi, Karnataka - 591302"
Karnataka,Belagavi,Kittur,591115,Kittur SO,Sub Post Office,"Fort Road, Kittur, Belagavi, Karnataka - 591115"
Karnataka,Belagavi,Mudalagi,591312,Mudalagi SO,Sub Post Office,"Main Road, Mudalagi, Belagavi, Karnataka - 591312"
Karnataka,Belagavi,Nippani,591237,Nippani SO,Sub Post Office,"Ashok Nagar, Nippani, Belagavi, Karnataka - 591237"
Karnataka,Belagavi,Raybag,591317,Raybag SO,Sub Post Office,"Station Road, Raybag, Belagavi, Karnataka - 591317"
Karnataka,Belagavi,Ramdurg,591123,Ramdurg SO,Sub Post Office,"Main Bazar, Ramdurg, Belagavi, Karnataka - 591123"
Karnataka,Belagavi,Savadatti,591126,Savadatti SO,Sub Post Office,"APMC Road, Savadatti, Belagavi, Karnataka - 591126"
Karnataka,Belagavi,Kagwad,591223,Kagwad SO,Sub Post Office,"Main Road, Kagwad, Belagavi, Karnataka - 591223"
Karnataka,Bengaluru Rural,Doddaballapura,561203,Doddaballapura HO,Head Post Office,"B.H. Road, Doddaballapura, Bengaluru Rural, Karnataka - 561203"
Karnataka,Bengaluru Rural,Devanahalli,562110,Devanahalli SO,Sub Post Office,"B.B. Road, Devanahalli, Bengaluru Rural, Karnataka - 562110"
Karnataka,Bengaluru Rural,Hosakote,562114,Hosakote SO,Sub Post Office,"Kolar Road, Hosakote, Bengaluru Rural, Karnataka - 562114"
Karnataka,Bengaluru Rural,Nelamangala,562123,Nelamangala SO,Sub Post Office,"B.H. Road, Nelamangala, Bengaluru Rural, Karnataka - 562123"
Karnataka,Bengaluru Urban,Bengaluru North,560001,Bengaluru GPO,Head Post Office,"Raj Bhavan Road, Ambedkar Veedhi, Bengaluru - 560001"
Karnataka,Bengaluru Urban,Bengaluru South,560004,Basavanagudi HO,Head Post Office,"Gandhi Bazar Main Road, Basavanagudi, Bengaluru - 560004"
Karnataka,Bengaluru Urban,Bengaluru East,560043,Kalyan Nagar SO,Sub Post Office,"HRBR Layout, Kalyan Nagar, Bengaluru - 560043"
Karnataka,Bengaluru Urban,Anekal,562106,Anekal SO,Sub Post Office,"Main Road, Anekal, Bengaluru Urban, Karnataka - 562106"
Karnataka,Bengaluru Urban,Yelahanka,560064,Yelahanka SO,Sub Post Office,"B.B. Road, Yelahanka, Bengaluru - 560064"
Karnataka,Bidar,Bidar,585401,Bidar HO,Head Post Office,"Near Ambedkar Circle, Bidar, Karnataka - 585401"
Karnataka,Bidar,Aurad,585326,Aurad SO,Sub Post Office,"Main Road, Aurad, Bidar, Karnataka - 585326"
Karnataka,Bidar,Basavakalyan,585327,Basavakalyan SO,Sub Post Office,"Fort Road, Basavakalyan, Bidar, Karnataka - 585327"
Karnataka,Bidar,Bhalki,585328,Bhalki SO,Sub Post Office,"Gunj Road, Bhalki, Bidar, Karnataka - 585328"
Karnataka,Bidar,Chitgoppa,585412,Chitgoppa SO,Sub Post Office,"Main Road, Chitgoppa, Bidar, Karnataka - 585412"
Karnataka,Bidar,Hulsoor,585416,Hulsoor SO,Sub Post Office,"Main Road, Hulsoor, Bidar, Karnataka - 585416"
Karnataka,Bidar,Humnabad,585330,Humnabad SO,Sub Post Office,"NH-9 Road, Humnabad, Bidar, Karnataka - 585330"
Karnataka,Bidar,Kamalnagar,585417,Kamalnagar SO,Sub Post Office,"Station Road, Kamalnagar, Bidar, Karnataka - 585417"
Karnataka,Chamarajanagar,Chamarajanagar,571313,Chamarajanagar HO,Head Post Office,"B. Rachaiah Double Road, Chamarajanagar, Karnataka - 571313"
Karnataka,Chamarajanagar,Gundlupet,571111,Gundlupet SO,Sub Post Office,"Ooty Road, Gundlupet, Chamarajanagar, Karnataka - 571111"
Karnataka,Chamarajanagar,Hanur,571439,Hanur SO,Sub Post Office,"Main Road, Hanur, Chamarajanagar, Karnataka - 571439"
Karnataka,Chamarajanagar,Kollegal,571440,Kollegal HO,Head Post Office,"Dr. Rajkumar Road, Kollegal, Chamarajanagar, Karnataka - 571440"
Karnataka,Chamarajanagar,Yelandur,571441,Yelandur SO,Sub Post Office,"Main Road, Yelandur, Chamarajanagar, Karnataka - 571441"
Karnataka,Chikkaballapur,Chikkaballapur,562101,Chikkaballapur HO,Head Post Office,"B.B. Road, Chikkaballapur, Karnataka - 562101"
Karnataka,Chikkaballapur,Bagepalli,561207,Bagepalli SO,Sub Post Office,"Main Road, Bagepalli, Chikkaballapur, Karnataka - 561207"
Karnataka,Chikkaballapur,Chelur,563124,Chelur SO,Sub Post Office,"Main Road, Chelur, Chikkaballapur, Karnataka - 563124"
Karnataka,Chikkaballapur,Chintamani,563125,Chintamani SO,Sub Post Office,"M.G. Road, Chintamani, Chikkaballapur, Karnataka - 563125"
Karnataka,Chikkaballapur,Gauribidanur,561208,Gauribidanur SO,Sub Post Office,"B.H. Road, Gauribidanur, Chikkaballapur, Karnataka - 561208"
Karnataka,Chikkaballapur,Gudibanda,561209,Gudibanda SO,Sub Post Office,"Main Road, Gudibanda, Chikkaballapur, Karnataka - 561209"
Karnataka,Chikkaballapur,Manchenahalli,561211,Manchenahalli SO,Sub Post Office,"Main Road, Manchenahalli, Chikkaballapur, Karnataka - 561211"
Karnataka,Chikkaballapur,Sidlaghatta,562105,Sidlaghatta SO,Sub Post Office,"T.B. Road, Sidlaghatta, Chikkaballapur, Karnataka - 562105"
Karnataka,Chikkamagaluru,Chikkamagaluru,577101,Chikkamagaluru HO,Head Post Office,"K.M. Road, Chikkamagaluru, Karnataka - 577101"
Karnataka,Chikkamagaluru,Ajjampura,577547,Ajjampura SO,Sub Post Office,"Station Road, Ajjampura, Chikkamagaluru, Karnataka - 577547"
Karnataka,Chikkamagaluru,Kadur,577548,Kadur SO,Sub Post Office,"B.H. Road, Kadur, Chikkamagaluru, Karnataka - 577548"
Karnataka,Chikkamagaluru,Kalasa,577124,Kalasa SO,Sub Post Office,"Main Road, Kalasa, Chikkamagaluru, Karnataka - 577124"
Karnataka,Chikkamagaluru,Koppa,577126,Koppa HO,Head Post Office,"Main Road, Koppa, Chikkamagaluru, Karnataka - 577126"
Karnataka,Chikkamagaluru,Mudigere,577132,Mudigere SO,Sub Post Office,"K.M. Road, Mudigere, Chikkamagaluru, Karnataka - 577132"
Karnataka,Chikkamagaluru,Narasimharajapura,577134,Narasimharajapura SO,Sub Post Office,"Main Road, N.R. Pura, Chikkamagaluru, Karnataka - 577134"
Karnataka,Chikkamagaluru,Sringeri,577139,Sringeri SO,Sub Post Office,"Bharathi Street, Sringeri, Chikkamagaluru, Karnataka - 577139"
Karnataka,Chikkamagaluru,Tarikere,577228,Tarikere SO,Sub Post Office,"B.H. Road, Tarikere, Chikkamagaluru, Karnataka - 577228"
Karnataka,Chitradurga,Chitradurga,577501,Chitradurga HO,Head Post Office,"Head Post Office Road, Near Gandhi Circle, Chitradurga - 577501"
Karnataka,Chitradurga,Chitradurga,577502,Chitradurga Fort SO,Sub Post Office,"Fort Road, Chitradurga, Karnataka - 577502"
Karnataka,Chitradurga,Challakere,577522,Challakere SO,Sub Post Office,"Bellary Road, Challakere, Chitradurga, Karnataka - 577522"
Karnataka,Chitradurga,Hiriyur,577598,Hiriyur SO,Sub Post Office,"Vedavathi Nagar, Hiriyur, Chitradurga, Karnataka - 577598"
Karnataka,Chitradurga,Holalkere,577526,Holalkere SO,Sub Post Office,"Main Road, Holalkere, Chitradurga, Karnataka - 577526"
Karnataka,Chitradurga,Hosadurga,577527,Hosadurga SO,Sub Post Office,"T.B. Circle, Hosadurga, Chitradurga, Karnataka - 577527"
Karnataka,Chitradurga,Molakalmuru,577535,Molakalmuru SO,Sub Post Office,"Main Road, Molakalmuru, Chitradurga, Karnataka - 577535"
Karnataka,Dakshina Kannada,Mangaluru,575001,Mangaluru HO,Head Post Office,"Pandeshwar, Mangaluru, Dakshina Kannada, Karnataka - 575001"
Karnataka,Dakshina Kannada,Bantwal,574211,Bantwal SO,Sub Post Office,"B.C. Road, Bantwal, Dakshina Kannada, Karnataka - 574211"
Karnataka,Dakshina Kannada,Belthangady,574214,Belthangady SO,Sub Post Office,"Main Road, Belthangady, Dakshina Kannada, Karnataka - 574214"
Karnataka,Dakshina Kannada,Kadaba,574221,Kadaba SO,Sub Post Office,"Main Road, Kadaba, Dakshina Kannada, Karnataka - 574221"
Karnataka,Dakshina Kannada,Moodabidri,574227,Moodabidri SO,Sub Post Office,"Bazar Road, Moodabidri, Dakshina Kannada, Karnataka - 574227"
Karnataka,Dakshina Kannada,Mulki,574154,Mulki SO,Sub Post Office,"NH-66, Mulki, Dakshina Kannada, Karnataka - 574154"
Karnataka,Dakshina Kannada,Puttur,574201,Puttur HO,Head Post Office,"Main Road, Puttur, Dakshina Kannada, Karnataka - 574201"
Karnataka,Dakshina Kannada,Sullia,574239,Sullia SO,Sub Post Office,"Main Road, Sullia, Dakshina Kannada, Karnataka - 574239"
Karnataka,Dakshina Kannada,Ullal,575020,Ullal SO,Sub Post Office,"Main Road, Ullal, Dakshina Kannada, Karnataka - 575020"
Karnataka,Davangere,Davangere,577001,Davangere HO,Head Post Office,"P.B. Road, Near Clock Tower, Davangere, Karnataka - 577001"
Karnataka,Davangere,Davangere,577004,MCC B Block SO,Sub Post Office,"MCC B Block, Davangere, Karnataka - 577004"
Karnataka,Davangere,Channagiri,577213,Channagiri SO,Sub Post Office,"N.H. Road, Channagiri, Davangere, Karnataka - 577213"
Karnataka,Davangere,Harihar,577601,Harihar SO,Sub Post Office,"P.B. Road, Harihar, Davangere, Karnataka - 577601"
Karnataka,Davangere,Honnali,577217,Honnali SO,Sub Post Office,"T.B. Circle, Honnali, Davangere, Karnataka - 577217"
Karnataka,Davangere,Jagalur,577528,Jagalur SO,Sub Post Office,"Main Road, Jagalur, Davangere, Karnataka - 577528"
Karnataka,Davangere,Nyamathi,577223,Nyamathi SO,Sub Post Office,"Main Road, Nyamathi, Davangere, Karnataka - 577223"
Karnataka,Dharwad,Dharwad,580001,Dharwad HO,Head Post Office,"Station Road, Dharwad, Karnataka - 580001"
Karnataka,Dharwad,Alnavar,581103,Alnavar SO,Sub Post Office,"Station Road, Alnavar, Dharwad, Karnataka - 581103"
Karnataka,Dharwad,Annigeri,582201,Annigeri SO,Sub Post Office,"Main Road, Annigeri, Dharwad, Karnataka - 582201"
Karnataka,Dharwad,Hubballi,580020,Hubballi HO,Head Post Office,"Station Road, Hubballi, Dharwad, Karnataka - 580020"
Karnataka,Dharwad,Kalaghatgi,581204,Kalaghatgi SO,Sub Post Office,"Main Road, Kalaghatgi, Dharwad, Karnataka - 581204"
Karnataka,Dharwad,Kundgol,581113,Kundgol SO,Sub Post Office,"Station Road, Kundgol, Dharwad, Karnataka - 581113"
Karnataka,Dharwad,Navalgund,582208,Navalgund SO,Sub Post Office,"Main Road, Navalgund, Dharwad, Karnataka - 582208"
Karnataka,Gadag,Gadag,582101,Gadag HO,Head Post Office,"Station Road, Gadag-Betageri, Karnataka - 582101"
Karnataka,Gadag,Gajendragad,582114,Gajendragad SO,Sub Post Office,"Main Road, Gajendragad, Gadag, Karnataka - 582114"
Karnataka,Gadag,Lakshmeshwar,582116,Lakshmeshwar SO,Sub Post Office,"Bazar Road, Lakshmeshwar, Gadag, Karnataka - 582116"
Karnataka,Gadag,Mundargi,582118,Mundargi SO,Sub Post Office,"Main Road, Mundargi, Gadag, Karnataka - 582118"
Karnataka,Gadag,Nargund,582207,Nargund SO,Sub Post Office,"Main Road, Nargund, Gadag, Karnataka - 582207"
Karnataka,Gadag,Ron,582209,Ron SO,Sub Post Office,"Main Road, Ron, Gadag, Karnataka - 582209"
Karnataka,Gadag,Shirahatti,582120,Shirahatti SO,Sub Post Office,"Main Road, Shirahatti, Gadag, Karnataka - 582120"
Karnataka,Hassan,Hassan,573201,Hassan HO,Head Post Office,"B.M. Road, Hassan, Karnataka - 573201"
Karnataka,Hassan,Alur,573213,Alur SO,Sub Post Office,"B.M. Road, Alur, Hassan, Karnataka - 573213"
Karnataka,Hassan,Arkalgud,573102,Arkalgud SO,Sub Post Office,"Main Road, Arkalgud, Hassan, Karnataka - 573102"
Karnataka,Hassan,Arsikere,573103,Arsikere HO,Head Post Office,"B.H. Road, Arsikere, Hassan, Karnataka - 573103"
Karnataka,Hassan,Belur,573115,Belur SO,Sub Post Office,"Main Road, Belur, Hassan, Karnataka - 573115"
Karnataka,Hassan,Channarayapatna,573116,Channarayapatna SO,Sub Post Office,"B.M. Road, Channarayapatna, Hassan, Karnataka - 573116"
Karnataka,Hassan,Holenarasipura,573211,Holenarasipura SO,Sub Post Office,"Fort Road, Holenarasipura, Hassan, Karnataka - 573211"
Karnataka,Hassan,Sakleshpur,573134,Sakleshpur SO,Sub Post Office,"B.M. Road, Sakleshpur, Hassan, Karnataka - 573134"
Karnataka,Haveri,Haveri,581110,Haveri HO,Head Post Office,"P.B. Road, Haveri, Karnataka - 581110"
Karnataka,Haveri,Byadgi,581106,Byadgi SO,Sub Post Office,"Main Road, Byadgi, Haveri, Karnataka - 581106"
Karnataka,Haveri,Hanagal,581104,Hanagal SO,Sub Post Office,"Main Road, Hanagal, Haveri, Karnataka - 581104"
Karnataka,Haveri,Hirekerur,581111,Hirekerur SO,Sub Post Office,"Main Road, Hirekerur, Haveri, Karnataka - 581111"
Karnataka,Haveri,Ranebennur,581115,Ranebennur SO,Sub Post Office,"P.B. Road, Ranebennur, Haveri, Karnataka - 581115"
Karnataka,Haveri,Rattihalli,581116,Rattihalli SO,Sub Post Office,"Main Road, Rattihalli, Haveri, Karnataka - 581116"
Karnataka,Haveri,Savanur,581118,Savanur SO,Sub Post Office,"Main Road, Savanur, Haveri, Karnataka - 581118"
Karnataka,Haveri,Shiggaon,581205,Shiggaon SO,Sub Post Office,"P.B. Road, Shiggaon, Haveri, Karnataka - 581205"
Karnataka,Kalaburagi,Kalaburagi,585101,Kalaburagi HO,Head Post Office,"Super Market Road, Kalaburagi, Karnataka - 585101"
Karnataka,Kalaburagi,Afzalpur,585301,Afzalpur SO,Sub Post Office,"Main Road, Afzalpur, Kalaburagi, Karnataka - 585301"
Karnataka,Kalaburagi,Aland,585302,Aland SO,Sub Post Office,"Main Road, Aland, Kalaburagi, Karnataka - 585302"
Karnataka,Kalaburagi,Chincholi,585307,Chincholi SO,Sub Post Office,"Main Road, Chincholi, Kalaburagi, Karnataka - 585307"
Karnataka,Kalaburagi,Chittapur,585211,Chittapur SO,Sub Post Office,"Station Road, Chittapur, Kalaburagi, Karnataka - 585211"
Karnataka,Kalaburagi,Jevargi,585310,Jevargi SO,Sub Post Office,"Main Road, Jevargi, Kalaburagi, Karnataka - 585310"
Karnataka,Kalaburagi,Kalagi,585312,Kalagi SO,Sub Post Office,"Main Road, Kalagi, Kalaburagi, Karnataka - 585312"
Karnataka,Kalaburagi,Kamalapur,585313,Kamalapur SO,Sub Post Office,"Main Road, Kamalapur, Kalaburagi, Karnataka - 585313"
Karnataka,Kalaburagi,Sedam,585222,Sedam SO,Sub Post Office,"Station Road, Sedam, Kalaburagi, Karnataka - 585222"
Karnataka,Kalaburagi,Shahabad,585228,Shahabad SO,Sub Post Office,"Station Road, Shahabad, Kalaburagi, Karnataka - 585228"
Karnataka,Kalaburagi,Yadrami,585325,Yadrami SO,Sub Post Office,"Main Road, Yadrami, Kalaburagi, Karnataka - 585325"
Karnataka,Kodagu,Madikeri,571201,Madikeri HO,Head Post Office,"College Road, Madikeri, Kodagu, Karnataka - 571201"
Karnataka,Kodagu,Kushalnagar,571234,Kushalnagar SO,Sub Post Office,"B.M. Road, Kushalnagar, Kodagu, Karnataka - 571234"
Karnataka,Kodagu,Ponnampet,571216,Ponnampet SO,Sub Post Office,"Main Road, Ponnampet, Kodagu, Karnataka - 571216"
Karnataka,Kodagu,Somwarpet,571236,Somwarpet SO,Sub Post Office,"Club Road, Somwarpet, Kodagu, Karnataka - 571236"
Karnataka,Kodagu,Virajpet,571218,Virajpet SO,Sub Post Office,"Main Road, Virajpet, Kodagu, Karnataka - 571218"
Karnataka,Kolar,Kolar,563101,Kolar HO,Head Post Office,"M.G. Road, Kolar, Karnataka - 563101"
Karnataka,Kolar,Bangarapet,563114,Bangarapet SO,Sub Post Office,"Station Road, Bangarapet, Kolar, Karnataka - 563114"
Karnataka,Kolar,Kolar Gold Fields,563122,Robertsonpet SO,Sub Post Office,"Geetha Road, KGF, Kolar, Karnataka - 563122"
Karnataka,Kolar,Malur,563130,Malur SO,Sub Post Office,"Main Road, Malur, Kolar, Karnataka - 563130"
Karnataka,Kolar,Mulbagal,563131,Mulbagal SO,Sub Post Office,"Main Road, Mulbagal, Kolar, Karnataka - 563131"
Karnataka,Kolar,Srinivaspur,563135,Srinivaspur SO,Sub Post Office,"Main Road, Srinivaspur, Kolar, Karnataka - 563135"
Karnataka,Koppal,Koppal,583231,Koppal HO,Head Post Office,"Jawahar Road, Koppal, Karnataka - 583231"
Karnataka,Koppal,Gangavathi,583227,Gangavathi SO,Sub Post Office,"CBS Gunj, Gangavathi, Koppal, Karnataka - 583227"
Karnataka,Koppal,Kanakagiri,583283,Kanakagiri SO,Sub Post Office,"Main Road, Kanakagiri, Koppal, Karnataka - 583283"
Karnataka,Koppal,Karatagi,583229,Karatagi SO,Sub Post Office,"Main Road, Karatagi, Koppal, Karnataka - 583229"
Karnataka,Koppal,Kukanoor,583232,Kukanoor SO,Sub Post Office,"Main Road, Kukanoor, Koppal, Karnataka - 583232"
Karnataka,Koppal,Kushtagi,583277,Kushtagi SO,Sub Post Office,"NH-13 Road, Kushtagi, Koppal, Karnataka - 583277"
Karnataka,Koppal,Yelburga,583236,Yelburga SO,Sub Post Office,"Main Road, Yelburga, Koppal, Karnataka - 583236"
Karnataka,Mandya,Mandya,571401,Mandya HO,Head Post Office,"Bengaluru-Mysuru Road, Mandya, Karnataka - 571401"
Karnataka,Mandya,Krishnarajapet,571426,K.R. Pet SO,Sub Post Office,"Main Road, K.R. Pet, Mandya, Karnataka - 571426"
Karnataka,Mandya,Maddur,571428,Maddur SO,Sub Post Office,"P.B. Road, Maddur, Mandya, Karnataka - 571428"
Karnataka,Mandya,Malavalli,571430,Malavalli SO,Sub Post Office,"Main Road, Malavalli, Mandya, Karnataka - 571430"
Karnataka,Mandya,Nagamangala,571432,Nagamangala SO,Sub Post Office,"T.B. Extension, Nagamangala, Mandya, Karnataka - 571432"
Karnataka,Mandya,Pandavapura,571434,Pandavapura SO,Sub Post Office,"Main Road, Pandavapura, Mandya, Karnataka - 571434"
Karnataka,Mandya,Srirangapatna,571438,Srirangapatna SO,Sub Post Office,"Main Road, Srirangapatna, Mandya, Karnataka - 571438"
Karnataka,Mysuru,Mysuru,570001,Mysuru HO,Head Post Office,"Ashoka Road, Lashkar Mohalla, Mysuru, Karnataka - 570001"
Karnataka,Mysuru,Heggadadevanakote,571114,H.D. Kote SO,Sub Post Office,"Main Road, H.D. Kote, Mysuru, Karnataka - 571114"
Karnataka,Mysuru,Hunsur,571105,Hunsur SO,Sub Post Office,"B.M. Road, Hunsur, Mysuru, Karnataka - 571105"
Karnataka,Mysuru,Krishnarajanagara,571602,K.R. Nagar SO,Sub Post Office,"V.V. Road, K.R. Nagar, Mysuru, Karnataka - 571602"
Karnataka,Mysuru,Nanjangud,571301,Nanjangud HO,Head Post Office,"R.P. Road, Nanjangud, Mysuru, Karnataka - 571301"
Karnataka,Mysuru,Periyapatna,571107,Periyapatna SO,Sub Post Office,"B.M. Road, Periyapatna, Mysuru, Karnataka - 571107"
Karnataka,Mysuru,Saligrama,571604,Saligrama SO,Sub Post Office,"Main Road, Saligrama, Mysuru, Karnataka - 571604"
Karnataka,Mysuru,Saragur,571121,Saragur SO,Sub Post Office,"Main Road, Saragur, Mysuru, Karnataka - 571121"
Karnataka,Mysuru,Tirumakudalu Narasipura,571124,T. Narasipura SO,Sub Post Office,"Main Road, T. Narasipura, Mysuru, Karnataka - 571124"
Karnataka,Raichur,Raichur,584101,Raichur HO,Head Post Office,"Station Road, Raichur, Karnataka - 584101"
Karnataka,Raichur,Devadurga,584111,Devadurga SO,Sub Post Office,"Main Road, Devadurga, Raichur, Karnataka - 584111"
Karnataka,Raichur,Lingsugur,584122,Lingsugur SO,Sub Post Office,"Bazar Road, Lingsugur, Raichur, Karnataka - 584122"
Karnataka,Raichur,Manvi,584123,Manvi SO,Sub Post Office,"Main Road, Manvi, Raichur, Karnataka - 584123"
Karnataka,Raichur,Maski,584124,Maski SO,Sub Post Office,"Main Road, Maski, Raichur, Karnataka - 584124"
Karnataka,Raichur,Sindhanur,584128,Sindhanur SO,Sub Post Office,"Kushtagi Road, Sindhanur, Raichur, Karnataka - 584128"
Karnataka,Raichur,Sirwar,584129,Sirwar SO,Sub Post Office,"Main Road, Sirwar, Raichur, Karnataka - 584129"
Karnataka,Ramanagara,Ramanagara,562159,Ramanagara HO,Head Post Office,"B.M. Road, Ramanagara, Karnataka - 562159"
Karnataka,Ramanagara,Channapatna,562160,Channapatna HO,Head Post Office,"B.M. Road, Channapatna, Ramanagara, Karnataka - 562160"
Karnataka,Ramanagara,Harohalli,562112,Harohalli SO,Sub Post Office,"Kanakapura Road, Harohalli, Ramanagara, Karnataka - 562112"
Karnataka,Ramanagara,Kanakapura,562117,Kanakapura SO,Sub Post Office,"M.G. Road, Kanakapura, Ramanagara, Karnataka - 562117"
Karnataka,Ramanagara,Magadi,562120,Magadi SO,Sub Post Office,"N.E.S. Extension, Magadi, Ramanagara, Karnataka - 562120"
Karnataka,Shivamogga,Shivamogga,577201,Shivamogga HO,Head Post Office,"Balraj Urs Road, Shivamogga, Karnataka - 577201"
Karnataka,Shivamogga,Bhadravathi,577301,Bhadravathi HO,Head Post Office,"B.H. Road, Bhadravathi, Shivamogga, Karnataka - 577301"
Karnataka,Shivamogga,Hosanagara,577418,Hosanagara SO,Sub Post Office,"Main Road, Hosanagara, Shivamogga, Karnataka - 577418"
Karnataka,Shivamogga,Sagar,577401,Sagar HO,Head Post Office,"B.H. Road, Sagar, Shivamogga, Karnataka - 577401"
Karnataka,Shivamogga,Shikaripura,577427,Shikaripura SO,Sub Post Office,"Main Road, Shikaripura, Shivamogga, Karnataka - 577427"
Karnataka,Shivamogga,Soraba,577429,Soraba SO,Sub Post Office,"Main Road, Soraba, Shivamogga, Karnataka - 577429"
Karnataka,Shivamogga,Thirthahalli,577432,Thirthahalli SO,Sub Post Office,"Azad Road, Thirthahalli, Shivamogga, Karnataka - 577432"
Karnataka,Tumakuru,Tumakuru,572101,Tumakuru HO,Head Post Office,"B.H. Road, Tumakuru, Karnataka - 572101"
Karnataka,Tumakuru,Chikkanayakanahalli,572214,Chikkanayakanahalli SO,Sub Post Office,"B.H. Road, Chikkanayakanahalli, Tumakuru, Karnataka - 572214"
Karnataka,Tumakuru,Gubbi,572216,Gubbi SO,Sub Post Office,"B.H. Road, Gubbi, Tumakuru, Karnataka - 572216"
Karnataka,Tumakuru,Koratagere,572129,Koratagere SO,Sub Post Office,"Main Road, Koratagere, Tumakuru, Karnataka - 572129"
Karnataka,Tumakuru,Kunigal,572130,Kunigal SO,Sub Post Office,"B.M. Road, Kunigal, Tumakuru, Karnataka - 572130"
Karnataka,Tumakuru,Madhugiri,572132,Madhugiri SO,Sub Post Office,"Gauribidanur Road, Madhugiri, Tumakuru, Karnataka - 572132"
Karnataka,Tumakuru,Pavagada,561202,Pavagada SO,Sub Post Office,"Main Road, Pavagada, Tumakuru, Karnataka - 561202"
Karnataka,Tumakuru,Sira,572137,Sira SO,Sub Post Office,"Ambedkar Nagar, Sira, Tumakuru, Karnataka - 572137"
Karnataka,Tumakuru,Tiptur,572201,Tiptur HO,Head Post Office,"B.H. Road, Tiptur, Tumakuru, Karnataka - 572201"
Karnataka,Tumakuru,Turuvekere,572227,Turuvekere SO,Sub Post Office,"Main Road, Turuvekere, Tumakuru, Karnataka - 572227"
Karnataka,Udupi,Udupi,576101,Udupi HO,Head Post Office,"Head Post Office Road, Ajjarkad, Udupi, Karnataka - 576101"
Karnataka,Udupi,Brahmavar,576213,Brahmavar SO,Sub Post Office,"NH-66, Brahmavar, Udupi, Karnataka - 576213"
Karnataka,Udupi,Byndoor,576214,Byndoor SO,Sub Post Office,"NH-66, Byndoor, Udupi, Karnataka - 576214"
Karnataka,Udupi,Hebri,576112,Hebri SO,Sub Post Office,"Main Road, Hebri, Udupi, Karnataka - 576112"
Karnataka,Udupi,Kapu,574106,Kapu SO,Sub Post Office,"NH-66, Kapu, Udupi, Karnataka - 574106"
Karnataka,Udupi,Karkala,574104,Karkala HO,Head Post Office,"Main Road, Karkala, Udupi, Karnataka - 574104"
Karnataka,Udupi,Kundapura,576201,Kundapura HO,Head Post Office,"Main Road, Kundapura, Udupi, Karnataka - 576201"
Karnataka,Uttara Kannada,Karwar,581301,Karwar HO,Head Post Office,"Kajubag, Karwar, Uttara Kannada, Karnataka - 581301"
Karnataka,Uttara Kannada,Ankola,581314,Ankola SO,Sub Post Office,"K.C. Road, Ankola, Uttara Kannada, Karnataka - 581314"
Karnataka,Uttara Kannada,Bhatkal,581320,Bhatkal SO,Sub Post Office,"Main Road, Bhatkal, Uttara Kannada, Karnataka - 581320"
Karnataka,Uttara Kannada,Dandeli,581325,Dandeli SO,Sub Post Office,"J.N. Road, Dandeli, Uttara Kannada, Karnataka - 581325"
Karnataka,Uttara Kannada,Haliyal,581329,Haliyal SO,Sub Post Office,"Main Road, Haliyal, Uttara Kannada, Karnataka - 581329"
Karnataka,Uttara Kannada,Honnavar,581334,Honnavar SO,Sub Post Office,"Bazar Road, Honnavar, Uttara Kannada, Karnataka - 581334"
Karnataka,Uttara Kannada,Joida,581186,Joida SO,Sub Post Office,"Main Road, Joida, Uttara Kannada, Karnataka - 581186"
Karnataka,Uttara Kannada,Kumta,581343,Kumta HO,Head Post Office,"Gibbs High School Road, Kumta, Uttara Kannada, Karnataka - 581343"
Karnataka,Uttara Kannada,Mundgod,581349,Mundgod SO,Sub Post Office,"Main Road, Mundgod, Uttara Kannada, Karnataka - 581349"
Karnataka,Uttara Kannada,Siddapur,581355,Siddapur SO,Sub Post Office,"Main Road, Siddapur, Uttara Kannada, Karnataka - 581355"
Karnataka,Uttara Kannada,Sirsi,581401,Sirsi HO,Head Post Office,"Yellapur Road, Sirsi, Uttara Kannada, Karnataka - 581401"
Karnataka,Uttara Kannada,Yellapur,581359,Yellapur SO,Sub Post Office,"NH-63, Yellapur, Uttara Kannada, Karnataka - 581359"
Karnataka,Vijayanagara,Hosapete,583201,Hosapete HO,Head Post Office,"Station Road, Hosapete, Vijayanagara, Karnataka - 583201"
Karnataka,Vijayanagara,Hadagali,583219,Hoovina Hadagali SO,Sub Post Office,"Main Road, Hoovina Hadagali, Vijayanagara, Karnataka - 583219"
Karnataka,Vijayanagara,Hagaribommanahalli,583212,Hagaribommanahalli SO,Sub Post Office,"Main Road, Hagaribommanahalli, Vijayanagara, Karnataka - 583212"
Karnataka,Vijayanagara,Harapanahalli,583131,Harapanahalli SO,Sub Post Office,"Main Road, Harapanahalli, Vijayanagara, Karnataka - 583131"
Karnataka,Vijayanagara,Kotturu,583134,Kotturu SO,Sub Post Office,"Main Road, Kotturu, Vijayanagara, Karnataka - 583134"
Karnataka,Vijayanagara,Kudligi,583135,Kudligi SO,Sub Post Office,"Main Road, Kudligi, Vijayanagara, Karnataka - 583135"
Karnataka,Vijayapura,Vijayapura,586101,Vijayapura HO,Head Post Office,"Station Road, Vijayapura, Karnataka - 586101"
Karnataka,Vijayapura,Almel,586202,Almel SO,Sub Post Office,"Main Road, Almel, Vijayapura, Karnataka - 586202"
Karnataka,Vijayapura,Babaleshwar,586113,Babaleshwar SO,Sub Post Office,"Main Road, Babaleshwar, Vijayapura, Karnataka - 586113"
Karnataka,Vijayapura,Basavana Bagewadi,586203,Basavana Bagewadi SO,Sub Post Office,"Main Road, Basavana Bagewadi, Vijayapura, Karnataka - 586203"
Karnataka,Vijayapura,Chadchan,586205,Chadchan SO,Sub Post Office,"Main Road, Chadchan, Vijayapura, Karnataka - 586205"
Karnataka,Vijayapura,Devara Hipparagi,586115,Devara Hipparagi SO,Sub Post Office,"Main Road, Devara Hipparagi, Vijayapura, Karnataka - 586115"
Karnataka,Vijayapura,Indi,586209,Indi SO,Sub Post Office,"Station Road, Indi, Vijayapura, Karnataka - 586209"
Karnataka,Vijayapura,Kolhar,586210,Kolhar SO,Sub Post Office,"Main Road, Kolhar, Vijayapura, Karnataka - 586210"
Karnataka,Vijayapura,Muddebihal,586212,Muddebihal SO,Sub Post Office,"Main Road, Muddebihal, Vijayapura, Karnataka - 586212"
Karnataka,Vijayapura,Nidagundi,586213,Nidagundi SO,Sub Post Office,"Main Road, Nidagundi, Vijayapura, Karnataka - 586213"
Karnataka,Vijayapura,Sindagi,586128,Sindagi SO,Sub Post Office,"Main Road, Sindagi, Vijayapura, Karnataka - 586128"
Karnataka,Vijayapura,Talikoti,586214,Talikoti SO,Sub Post Office,"Main Road, Talikoti, Vijayapura, Karnataka - 586214"
Karnataka,Vijayapura,Tikota,586130,Tikota SO,Sub Post Office,"Main Road, Tikota, Vijayapura, Karnataka - 586130"
Karnataka,Yadgir,Yadgir,585201,Yadgir HO,Head Post Office,"Station Road, Yadgir, Karnataka - 585201"
Karnataka,Yadgir,Gurmitkal,585214,Gurmitkal SO,Sub Post Office,"Main Road, Gurmitkal, Yadgir, Karnataka - 585214"
Karnataka,Yadgir,Hunsagi,585215,Hunsagi SO,Sub Post Office,"Main Road, Hunsagi, Yadgir, Karnataka - 585215"
Karnataka,Yadgir,Shahapur,585223,Shahapur SO,Sub Post Office,"Main Road, Shahapur, Yadgir, Karnataka - 585223"
Karnataka,Yadgir,Shorapur,585224,Shorapur SO,Sub Post Office,"Main Road, Shorapur, Yadgir, Karnataka - 585224"
Karnataka,Yadgir,Wadagera,585355,Wadagera SO,Sub Post Office,"Main Road, Wadagera, Yadgir, Karnataka - 585355"
'''


@st.cache_data
def load_post_offices():
    data = pd.read_csv(StringIO(POST_OFFICE_DATA.strip()), dtype=str)
    data = data.apply(lambda col: col.str.strip())
    return data


df = load_post_offices()

# Nicer column names for tables shown on the page
DISPLAY_NAMES = {
    "Taluk": "Taluk",
    "PIN_Code": "Pin Code",
    "Post_Office_Name": "Post Office / Branch",
    "Office_Type": "Office Type",
    "Post_Office_Address": "Address",
}

# ---------- SAMPLE DATA: parcel ID -> parcel details (made-up) ----------
# Date format is YYYY-MM-DD HH:MM
MANUAL_PARCELS = {
    "SP1001": {
        "pincode": "577501", "sender": "Anitha R (Bengaluru)", "receiver": "Kiran M",
        "delivery_address": "No. 12, 3rd Cross, Vidyanagar, Chitradurga - 577501",
        "booked_on": "2026-12-04 10:15", "expected_delivery": "2026-12-08",
        "delivered_on": "2026-12-07 14:30",
        "events": [
            ("2026-12-04 10:15", "Bengaluru GPO", "Parcel booked"),
            ("2026-12-05 09:00", "Bengaluru Sorting Hub", "Dispatched"),
            ("2026-12-06 16:40", "Davangere Sorting Office", "Arrived"),
            ("2026-12-07 08:30", "Chitradurga Head Post Office", "Out for delivery"),
            ("2026-12-07 14:30", "Chitradurga Town", "Delivered"),
        ],
    },
    "SP1002": {
        "pincode": "577001", "sender": "Mahesh G (Mysuru)", "receiver": "Pooja H",
        "delivery_address": "No. 45, 5th Main, MCC B Block, Davangere - 577001",
        "booked_on": "2026-12-01 11:00", "expected_delivery": "2026-12-05",
        "delivered_on": "2026-12-08 11:15",
        "events": [
            ("2026-12-01 11:00", "Mysuru Head Post Office", "Parcel booked"),
            ("2026-12-02 18:00", "Mysuru Sorting Hub", "Dispatched"),
            ("2026-12-04 10:20", "Bengaluru Sorting Hub", "Held - sorting backlog"),
            ("2026-12-07 17:00", "Davangere Sorting Office", "Arrived"),
            ("2026-12-08 09:00", "Davangere Head Post Office", "Out for delivery"),
            ("2026-12-08 11:15", "Davangere City", "Delivered"),
        ],
    },
    "SP1003": {
        "pincode": "577201", "sender": "Deepa S (Bengaluru)", "receiver": "Arun K",
        "delivery_address": "No. 8, Gandhi Bazaar Road, Shivamogga - 577201",
        "booked_on": "2026-12-09 13:20", "expected_delivery": "2026-12-14",
        "delivered_on": None,
        "events": [
            ("2026-12-09 13:20", "Bengaluru GPO", "Parcel booked"),
            ("2026-12-10 07:30", "Bengaluru Sorting Hub", "Dispatched"),
            ("2026-12-10 21:10", "Shivamogga Sorting Office", "Arrived"),
            ("2026-12-11 08:45", "Shivamogga Head Post Office", "Out for delivery"),
        ],
    },
    "SP1004": {
        "pincode": "583101", "sender": "Rohit B (Belagavi)", "receiver": "Meena T",
        "delivery_address": "No. 22, Cowl Bazaar, Ballari - 583101",
        "booked_on": "2026-12-02 15:00", "expected_delivery": "2026-12-09",
        "delivered_on": None,
        "events": [
            ("2026-12-02 15:00", "Belagavi Head Post Office", "Parcel booked"),
            ("2026-12-03 10:00", "Belagavi Sorting Hub", "Dispatched"),
            ("2026-12-05 14:30", "Hubballi Sorting Office", "Arrived"),
            ("2026-12-08 09:15", "Hubballi Sorting Office", "Waiting for onward transport"),
        ],
    },
}


# ---------- AUTO PARCELS: one sample parcel for EVERY pin code, numbered in order ----------
# SP1001, SP1002, SP1003 ... follow the order of the post office table at the top.
# (SP1001 - SP1004 keep their hand-written details above; the rest continue from SP1005.)
# The number of a pin code never changes unless you add or remove rows in the middle of the table.
STATUS_PATTERNS = ["on_time", "late", "on_the_way", "delayed"]


FIRST_NAMES = ["Anitha", "Kiran", "Pooja", "Arun", "Meena", "Rohit", "Deepa", "Mahesh",
               "Savitha", "Naveen", "Lakshmi", "Ganesh", "Kavitha", "Harish", "Rekha", "Sandeep",
               "Bhavana", "Vijay", "Shruthi", "Manoj", "Divya", "Yogesh", "Chaitra", "Ramesh"]
SURNAMES = ["Gowda", "Shetty", "Naik", "Hegde", "Patil", "Reddy", "Kulkarni", "Bhat",
            "Rao", "Murthy", "Swamy", "Desai", "Kumar"]


def make_people(number):
    """Sample sender and receiver names (made-up), different for every parcel number."""
    sender = f"{FIRST_NAMES[(number * 5) % 24]} {SURNAMES[(number * 3) % 13]}"
    shift = 0
    while True:
        receiver = f"{FIRST_NAMES[(number * 11 + 7 + shift) % 24]} {SURNAMES[(number * 7 + 4 + shift) % 13]}"
        if receiver != sender:
            return sender, receiver
        shift += 1


def build_auto_parcel(number, row):
    """Make one sample parcel (made-up dates) for a post office row."""
    pattern = STATUS_PATTERNS[number % 4]
    sender_name, receiver_name = make_people(number)
    place = row["Post_Office_Name"]
    taluk = row["Taluk"]
    pin = row["PIN_Code"]
    base = datetime(2026, 12, 1, 10, 0) + timedelta(hours=number % 24)

    def stamp(days, hours=0):
        return (base + timedelta(days=days, hours=hours)).strftime("%Y-%m-%d %H:%M")

    booked = stamp(0)
    events = [(booked, "Bengaluru GPO", "Parcel booked"),
              (stamp(1), "Bengaluru Sorting Hub", "Dispatched"),
              (stamp(3), f"{row['District']} Sorting Office", "Arrived")]

    if pattern == "on_time":
        expected = stamp(7)[:10]
        delivered = stamp(5, 4)
        events += [(stamp(5), place, "Out for delivery"), (delivered, f"{taluk} Town", "Delivered")]
    elif pattern == "late":
        expected = stamp(5)[:10]
        delivered = stamp(8, 3)
        events += [(stamp(7, 5), "Held at sorting office", "Held - sorting backlog"),
                   (stamp(8), place, "Out for delivery"), (delivered, f"{taluk} Town", "Delivered")]
    elif pattern == "on_the_way":
        expected = "2026-12-20"
        delivered = None
        events += [(stamp(9), place, "Out for delivery")]
    else:  # delayed
        expected = "2026-12-09"
        delivered = None
        events += [(stamp(6), f"{row['District']} Sorting Office", "Waiting for onward transport")]

    return {
        "pincode": pin,
        "sender": f"{sender_name} (Bengaluru)",
        "receiver": f"{receiver_name} ({taluk})",
        "delivery_address": row["Post_Office_Address"],
        "booked_on": booked,
        "expected_delivery": expected,
        "delivered_on": delivered,
        "events": events,
    }


PARCELS = dict(MANUAL_PARCELS)
PARCEL_ID_OF_PIN = {}          # pin code -> parcel ID (used by the lookup table)

# The 4 hand-written parcels keep their own pin codes ...
for _pid, _p in MANUAL_PARCELS.items():
    PARCEL_ID_OF_PIN[_p["pincode"]] = _pid

# ... every other pin code gets the next number in order: SP1005, SP1006, SP1007 ...
_next = len(MANUAL_PARCELS) + 1
for _idx, _row in df.iterrows():
    if _row["PIN_Code"] in PARCEL_ID_OF_PIN:
        continue
    _pid = f"SP{1000 + _next}"
    PARCEL_ID_OF_PIN[_row["PIN_Code"]] = _pid
    PARCELS[_pid] = build_auto_parcel(_next, _row)
    _next += 1

# ---------- SAMPLE POSTMEN (made-up names) ----------
# Every pin code gets one sample postman, picked automatically from the pin code.
POSTMAN_NAMES = ["Ravi Kumar", "Suresh Gowda", "Manjunath S", "Basavaraj K", "Prakash N",
                 "Hanumanthappa B", "Vinayak P", "Ramesh Shetty", "Mahesh Naik",
                 "Shivakumar T", "Lokesh M", "Nagaraj H"]


def make_postman(pincode, taluk):
    number = int(pincode)
    return {
        "name": POSTMAN_NAMES[number % len(POSTMAN_NAMES)],
        "employee_id": f"KA-PM-{pincode[-4:]}",
        "phone": f"00000 {number % 100000:05d}",   # sample number, not a real phone
        "area": f"{taluk} Town",
        "duty_hours": "9:00 AM - 5:00 PM",
    }


# ---------- HELPER FUNCTIONS ----------
def nice_date(text):
    """Turn '2026-12-07 14:30' into '07 Dec 2026, 02:30 PM'."""
    return datetime.strptime(text, "%Y-%m-%d %H:%M").strftime("%d %b %Y, %I:%M %p")


def delivery_status(parcel):
    """Returns (kind, message) saying if the parcel is on time or delayed."""
    expected = datetime.strptime(parcel["expected_delivery"], "%Y-%m-%d")
    expected_end = expected.replace(hour=23, minute=59)

    if parcel["delivered_on"]:
        delivered = datetime.strptime(parcel["delivered_on"], "%Y-%m-%d %H:%M")
        if delivered <= expected_end:
            return "success", "✅ Delivered ON TIME"
        days_late = (delivered.date() - expected.date()).days
        return "error", f"❌ Delivered LATE by {days_late} day(s)"

    if datetime.now() > expected_end:
        return "warning", "⚠️ DELAYED - expected delivery date has passed, parcel not delivered yet"
    return "info", "🚚 On the way - running on schedule"


def show_post_office(row):
    st.success("Post office found")
    c1, c2 = st.columns(2)
    c1.metric("District", row["District"])
    c2.metric("Taluk", row["Taluk"])
    c3, c4 = st.columns(2)
    c3.metric("Post Office / Branch", row["Post_Office_Name"])
    c4.metric("Office Type", row["Office_Type"])

    st.subheader("Post Office Address")
    st.info(row["Post_Office_Address"])
    st.markdown(f"**Sample Parcel ID for this pin code:** `{PARCEL_ID_OF_PIN[row['PIN_Code']]}`")

    # Head office(s) of this district
    heads = df[(df["District"] == row["District"]) & (df["Office_Type"] == "Head Post Office")]
    st.subheader(f"🏢 Head Post Office - {row['District']} District")
    st.dataframe(heads[["Post_Office_Name", "PIN_Code", "Post_Office_Address"]]
                 .rename(columns=DISPLAY_NAMES), hide_index=True)


def show_postman(row):
    st.subheader("👮 Postman Details (sample data)")
    man = make_postman(row["PIN_Code"], row["Taluk"])
    c1, c2, c3 = st.columns(3)
    c1.markdown(f"**Name**  \n{man['name']}")
    c2.markdown(f"**Employee ID**  \n{man['employee_id']}")
    c3.markdown(f"**Phone**  \n{man['phone']}")
    c4, c5 = st.columns(2)
    c4.markdown(f"**Delivery Area**  \n{man['area']}")
    c5.markdown(f"**Duty Hours**  \n{man['duty_hours']}")


def show_parcel(parcel_id, row):
    parcel = PARCELS[parcel_id]
    st.subheader("📦 Parcel Tracking (sample data)")

    kind, message = delivery_status(parcel)
    getattr(st, kind)(message)

    last_event = parcel["events"][-1]   # current location = last tracking event

    c1, c2, c3 = st.columns(3)
    c1.markdown(f"**Parcel ID**  \n{parcel_id}")
    c2.markdown(f"**Booked On**  \n{nice_date(parcel['booked_on'])}")
    expected_text = datetime.strptime(parcel["expected_delivery"], "%Y-%m-%d").strftime("%d %b %Y")
    c3.markdown(f"**Expected Delivery**  \n{expected_text}")

    c4, c5, c6 = st.columns(3)
    c4.markdown(f"**Current Location**  \n{last_event[1]}")
    c5.markdown(f"**Current Status**  \n{last_event[2]}")
    if parcel["delivered_on"]:
        c6.markdown(f"**Delivered On**  \n{nice_date(parcel['delivered_on'])}")
    else:
        c6.markdown("**Delivered On**  \nNot delivered yet")

    c7, c8 = st.columns(2)
    c7.markdown(f"**Sender**  \n{parcel['sender']}")
    c8.markdown(f"**Receiver**  \n{parcel['receiver']}")

    st.markdown(f"**Delivery District**  \n{row['District']}")
    st.markdown(f"**Delivery Address**  \n{parcel['delivery_address']}")

    st.markdown("**Tracking History**")
    rows = [(nice_date(when), where, what) for when, where, what in parcel["events"]]
    table = pd.DataFrame(rows, columns=["Date & Time", "Location", "Status"])
    st.dataframe(table, hide_index=True)


# ---------- PAGE ----------
st.title("📮 Karnataka Post Tracker")
st.caption(f"{len(df)} post offices  •  {df['District'].nunique()} districts  •  "
           f"{(df['Office_Type'] == 'Head Post Office').sum()} head post offices")

tab1, tab2 = st.tabs(["🔍 Track by Pin Code", "🗺️ Browse by District"])

# ===== TAB 1: pin code + parcel tracking =====
with tab1:
    st.write("Enter a pin code to see the post office and postman. Add a Parcel ID to track your parcel.")
    col_a, col_b = st.columns(2)
    pincode = col_a.text_input("Enter Pin Code", max_chars=6, placeholder="Example: 577501").strip()
    parcel_id = col_b.text_input("Parcel ID (optional)", placeholder="Example: SP1001 (see Parcel ID in Browse by District)").strip().upper()

    if st.button("Search"):
        match = df[df["PIN_Code"] == pincode]
        if match.empty:
            st.error("Pin code not found. Please check the pin code and try again.")
        elif parcel_id and parcel_id not in PARCELS:
            st.error("Parcel ID not found. Please check the Parcel ID and try again.")
        elif parcel_id and PARCELS[parcel_id]["pincode"] != pincode:
            st.warning("This parcel is not for the pin code you entered. Please check both and try again.")
        else:
            row = match.iloc[0]
            show_post_office(row)
            show_postman(row)
            if parcel_id:
                show_parcel(parcel_id, row)

# ===== TAB 2: browse all post offices of a district =====
with tab2:
    st.write("Pick a district to see all its pin codes, branches and addresses.")
    district = st.selectbox("District", sorted(df["District"].unique()))
    types = st.multiselect("Office Type", ["Head Post Office", "Sub Post Office"],
                           default=["Head Post Office", "Sub Post Office"])
    search_text = st.text_input("Filter by taluk or post office name (optional)").strip()

    view = df[(df["District"] == district) & (df["Office_Type"].isin(types))]
    if search_text:
        keep = (view["Taluk"].str.contains(search_text, case=False, na=False) |
                view["Post_Office_Name"].str.contains(search_text, case=False, na=False))
        view = view[keep]

    m1, m2, m3 = st.columns(3)
    m1.metric("Post Offices Shown", len(view))
    m2.metric("Head Post Offices", int((view["Office_Type"] == "Head Post Office").sum()))
    m3.metric("Sub Post Offices", int((view["Office_Type"] == "Sub Post Office").sum()))

    view = view.copy()
    view["Parcel_ID"] = view["PIN_Code"].map(PARCEL_ID_OF_PIN)
    st.dataframe(view[["Parcel_ID", "Taluk", "PIN_Code", "Post_Office_Name", "Office_Type", "Post_Office_Address"]]
                 .rename(columns={**DISPLAY_NAMES, "Parcel_ID": "Parcel ID"}), hide_index=True)