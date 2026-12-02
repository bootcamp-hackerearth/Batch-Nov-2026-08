def logging_decorator(func):

    def wrapper():
        print("Function started")

        func()

        print("Function completed")

    return wrapper


@logging_decorator
def greet():
    print("Hello, welcome to Python")


greet()