import sys; sys.path.insert(0,"E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R
tests=["𐝉","𐝉\U0001076b","\U0001076b𐝉","double mina",".3","13/20","|||||||||||||","𐝆𐝁","𐝓"]
for t in tests:
    print(repr(t), "structural=",R.is_structural(t),"numeral=",R.is_numeral(t))
