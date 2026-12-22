import board
from ioport import Port8
import math


#multiplies a 3x3 matrix by a 3x3 matrix
def matrix_multiplication_3x3(A, B):
    return [
        [A[0][0]*B[0][0] + A[0][1]*B[1][0] + A[0][2]*B[2][0],
         A[0][0]*B[0][1] + A[0][1]*B[1][1] + A[0][2]*B[2][1],
         A[0][0]*B[0][2] + A[0][1]*B[1][2] + A[0][2]*B[2][2]],
         
        [A[1][0]*B[0][0] + A[1][1]*B[1][0] + A[1][2]*B[2][0],
         A[1][0]*B[0][1] + A[1][1]*B[1][1] + A[1][2]*B[2][1],
         A[1][0]*B[0][2] + A[1][1]*B[1][2] + A[1][2]*B[2][2]],
         
        [A[2][0]*B[0][0] + A[2][1]*B[1][0] + A[2][2]*B[2][0],
         A[2][0]*B[0][1] + A[2][1]*B[1][1] + A[2][2]*B[2][1],
         A[2][0]*B[0][2] + A[2][1]*B[1][2] + A[2][2]*B[2][2]]
    ]

# multiplies a 3x3 matrix by a 3x1 vector
def matrix_vector_multiplication_3x3_and_3x1(M, v):
    return (
        M[0][0]*v[0] + M[0][1]*v[1] + M[0][2]*v[2],
        M[1][0]*v[0] + M[1][1]*v[1] + M[1][2]*v[2],
        M[2][0]*v[0] + M[2][1]*v[1] + M[2][2]*v[2]
    )

#dac setup
outp1 = Port8(board.GP0)
outp2 = Port8(board.GP8)

#these are the vertices for our orginal cube.
vertices = [
    (-1, -1, -1), ( 1, -1, -1), ( 1,  1, -1), (-1,  1, -1),
    (-1, -1,  1), ( 1, -1,  1), ( 1,  1,  1), (-1,  1,  1)
]

#these are all the different lines we need to take from a vertex to the next draw our entire shape.
#Note: some lines get passed through multiple times, which is slighlty inneficient but makes the implementation easier
path = [0, 1, 2, 3, 0, 4, 5, 6, 7, 4, 5, 1, 2, 6, 7, 3, 0]

angle_x, angle_y, angle_z = 0.0, 0.0, 0.0

#steps represents the overall quality of our output, kind of like pixels. Increasing slows
#down the rate of output though, so it must be juggled with the refresh rate of the oscilliscope 
#to achieve the desired output. I have had sucess at 100ms with a STEPS value of 50
STEPS = 100

#our outputs can only have a range of 0 to 255. Our square would be centered at half of our range = 255/2 = 127.5, so 
#then our furthest point from the origin should be less than 127.5. This would be a point at sqrt(23) = 1.73 in our cube, whic corresponds to
# 127/sqrt(3) in the actual output, which is 73.3. So the scale should be less than 73.3
SCALE = 70  

#since in our calculations, our square is centered at 0, but our outputs must be positive, we shift up 
#the output to half of our range = 127.5.
OFFSET = 128 

#constants for how much we want to change each angle each time we draw
DELTA_ANGLE_X = 0.05
DELTA_ANGLE_Y = 0.04
DELTA_ANGLE_Z = 0.04

#while loop that continuously rotates and draws a cube
while True:
    #calculate the trig functions at the beginning of the frame so
    #we don't have to multiple times
    cx, sx = math.cos(angle_x), math.sin(angle_x)
    cy, sy = math.cos(angle_y), math.sin(angle_y)
    cz, sz = math.cos(angle_z), math.sin(angle_z)

    #these are the transformation matrices for rotation around
    #each axis
    # equations from: https://math.libretexts.org/Bookshelves/Applied_Mathematics/Mathematics_for_Game_Developers_(Burzynski)/04%3A_Matrices/4.06%3A_Rotation_Matrices_in_3-Dimensions

    Rx = [[1,  0,   0],
          [0,  cx, -sx],
          [0,  sx,  cx]]

    Ry = [[ cy, 0, sy],
          [  0, 1,  0],
          [-sy, 0, cy]]

    Rz = [[cz, -sz, 0],
          [sz,  cz, 0],
          [ 0,   0, 1]]

    # combine them into a single Rotation Matrix (Rz * Ry * Rx)
    R_xy = matrix_multiplication_3x3(Ry, Rx)
    Master_Matrix = matrix_multiplication_3x3(Rz, R_xy)
    
    #a list of all the points we pass through in order to draw the new cube in order
    new_cube_points = []
    
    # apply the combined rotation matrix to all vertices
    for v in vertices:
        
        rotated_v = matrix_vector_multiplication_3x3_and_3x1(Master_Matrix, v)
        
        # since we are only projecting on a two dimensional plane, we only need x and y.
        x3, y3 = rotated_v[0], rotated_v[1]

        #scale up to fit the 8 bit output of the dac. Further explanation in the constant definitions.
        output_x = int(x3 * SCALE + OFFSET)
        output_y = int(y3 * SCALE + OFFSET)

        new_cube_points.append((output_x, output_y))

    #draw the continuously traced wire-frame onto the DACs
    for i in range(len(path) - 1):
        
        x0, y0 = new_cube_points[path[i]]
        x1, y1 = new_cube_points[path[i+1]]
        
        dx = x1 - x0
        dy = y1 - y0

        #we can use dx and dy to treat the path between vertices like
        # linear lines and then trace them by incrementing up our line
        for step in range(STEPS):
            curr_x = x0 + (dx * step) // STEPS
            curr_y = y0 + (dy * step) // STEPS

            outp1.write(curr_x)
            outp2.write(curr_y)
    
    #increment our angles
    angle_x += DELTA_ANGLE_X
    angle_y += DELTA_ANGLE_Y
    angle_z += DELTA_ANGLE_Z