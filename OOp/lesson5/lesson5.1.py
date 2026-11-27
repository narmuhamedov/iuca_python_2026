import turtle

screen = turtle.Screen()
screen.title('Управления черепахой')
screen.bgcolor("white")

t = turtle.Turtle()
t.shape('turtle')
t.speed(0)
t.pensize(3)

def move_forward():
    t.forward(20)

def move_backward():
    t.backward(20)

def turn_left():
    t.left(15)

def turn_right():
    t.right(15)


def toggle_pen():
    if t.isdown:
        t.penup()
    else:
        t.pendown()

def clear_screen():
    t.clear()



screen.listen()

screen.onkey(move_forward, 'Up')
screen.onkey(move_backward, "Down")
screen.onkey(turn_left, 'Left')
screen.onkey(turn_right, 'Right')
screen.onkey(toggle_pen, 'space')
screen.onkey(clear_screen, 'c')

turtle.done()