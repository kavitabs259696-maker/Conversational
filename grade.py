def get_grade(score_list):
average=sum(score_list) / len(scores)  
average=sum(scores)  
if average>=90:
    return "A"
elif average>=80:
     return "B"
elif average>=70:
    return "C"
else:
     return "F"
marks = [85,90,78,92]
grade=get_garde(scores)
print(garde)