# def calculator():
#     try:
#         a=float(input("enter the first number: "))
#         b=float(input("enter the second number: "))
#     except ValueError:
#         print("invalid input")
#         return
#     op=input("enter the operator (+, -, *, /): ")
#     if op=="+":
#         print(a+b)
#     elif op=="-":
#         print(a-b)
#     elif op=="*":
#         print(a*b)
#     elif op=="/":
#         if b==0:
#             print("cannot divide by zero")
#             return
#         print(a/b)
#     else:
#         print("invalid operator")



# calculator()



def grade_categorizer():
    try:
        grade=int(input("enter the grade: "))
        if grade>=90:
            print("A")
        elif grade>=80:
            print("B")
        elif grade>=70:
            print("C")
        elif grade>=60:
            print("D")
        else:
            print("F")
    except ValueError:
            print("invalid input")
            return


grade_categorizer()