I have a file in mcps/regulations that is a pdf. This PDF 
contains all of the fishing regulations for inland waterways in 
pennsylvania. I want to structure every single piece of legal 
regulations from this pdf into a separate txt document or csv. It
 can be multiple files if that makes more sense to break up.

I need the data to be parsible so that a fisherman can easily 
know for a species of fish: where it can be fished, how big it 
has to be to be legal (max and min), what time of year it is in 
season, how many can be taken (creel), and how safe it is to eat 
(seen in the advisory sections in the last couple pages). I want 
this easily indexed so that I can also search by waterway (maybe 
by name or lat long) of what regulations or bans are in place for
 that body of water. 
 
Please parse this document and output a 
pa-inland-waterways text document that outputs all of the legal 
info, not exlcuding any 





can you use @mcps/regulations/pa-inland-waterways-regulations.txt to 
output the following:
1. a list of all fish species, pa-fish.txt
2. a list of all known waterways, pa-waterways.txt
3. a file fish-info.json in the format, for each fish, a list of 
{species, size, season, creel limits, advisory info} 