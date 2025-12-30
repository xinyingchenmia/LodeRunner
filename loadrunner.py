import pygame
def calculate_picture(pic,x0,y0,w,h):
    r,g,b= 0,0,0
    for i in range(w):
        for j in range(h):
            r += pic.get_at((i+x0,j+y0))[0]
            g += pic.get_at((i+x0,j+y0))[1]
            b += pic.get_at((i+x0,j+y0))[2]
    return r//(i*j),g//(i*j),b//(i*j)
def find_picture(r,g,b):
    mindelta = 99999999999
    mincolorindex= 0    
    for i in range(len(colorList)):
        d = abs(r-colorList[i][0])+abs(g-colorList[i][1])+abs(b-colorList[i][2])
        if d < mindelta:
            mindelta = d
            mincolorindex = i
    return mincolorindex
picturefileList = ['box.bmp','bar.bmp','ladder.bmp','ground.bmp','vground.bmp','lr01.bmp','lp02.bmp','floor.bmp']
pictureList = []
colorList = []
nameList = ['B','-','H','#','.','R','P','=',' ']
resultList = []
for i in range(len(picturefileList)):
    file = pygame.image.load(picturefileList[i])
    pictureList.append(file)
masterpic = pygame.image.load('level06.png')
w,h = masterpic.get_size()
for picture in pictureList:
    picturew,pictureh = picture.get_size()
    colorList.append(calculate_picture(picture,0,0,picturew,pictureh))
colorList.append([0,0,0])
for i in range(16):
    line = ''
    for j in range(28):
        r,g,b = calculate_picture(masterpic,int(w/28*j),int(h/16*i),w//28,h//16)
        index = find_picture(r,g,b)
        line += nameList[index]
    resultList.append(line+'\n')
f = open("loderunner.txt","w")
for i in range(len(resultList)):
    f.write(resultList[i])
    print(resultList[i])
f.close()
