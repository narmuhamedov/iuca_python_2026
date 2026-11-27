import turtle

screen = turtle.Screen()
screen.bgcolor('black')

t = turtle.Turtle()
t.speed(3)
colors = ['red', 'yellow', 'cyan', 'lime', 'magenta', 'orange']

for i in range(180):
    t.pencolor(colors[i % len (colors)])
    t.forward(i*1.5)
    t.right(59)

turtle.done()