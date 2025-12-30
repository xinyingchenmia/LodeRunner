import pygame, time, sys, random
SCREEN_WIDTH, SCREEN_HEIGHT, MAX_RADIUS = 900,600,540
PIC_WIDTH,PIC_HEIGHT = 30,33
GRID_COLS, GRID_ROWS = 28,16
HOLE_ID,SPACE_ID, VGROUND_ID, GROUND_ID,FLOOR_ID,BAR_ID,LADDER_ID,HLADDER_ID,\
BOX_ID,POLICE_ID = -1,0,1,2,3,4,5,6,7,8
ONGROUND_STAT,ONLADDER_STAT,AUTO_STAT,RHOLE_STAT,LHOLE_STAT,WAIT_STAT\
                    = 9,10,11,12,13,99
ROLE_LIST = '.#=-HTBPR'
SPEED_X = [1,0,-1,0,0]
SPEED_Y = [0,1,0,-1,0]
ACT_RENT = 3
def RT_init_pic(pf):
    pic = pygame.image.load(pf)
    pic.set_colorkey((0,0,0))
    return pic
def RT_init_piclist(fList):
    picList = []
    for pf in fList:
        pic = RT_init_pic(pf)
        picList.append(pic)
    return picList
def RT_draw_circle(scr,r):
    W,H = SCREEN_WIDTH//2,SCREEN_HEIGHT//2
    hMax = H-r
    if hMax > 0:
        scr.fill((0,0,0),(0,0,SCREEN_WIDTH,hMax))
        scr.fill((0,0,0),(0,SCREEN_HEIGHT-hMax,SCREEN_WIDTH,SCREEN_HEIGHT))
    for y in range(r,-1,-1):
        x = (r*r-y*y)**0.5
        scr.fill((0,0,0),(0,H-y,W-x,1))
        scr.fill((0,0,0),(W+x,H-y,W-x,1))
        scr.fill((0,0,0),(0,H+y,W-x,1))
        scr.fill((0,0,0),(W+x,H+y,W-x,1))
    return

class CLS_box(object):
    def __init__(self,pic,x0,y0,gx,gy):
        self.pic = pic
        self.x0,self.y0 = x0,y0
        self.gx,self.gy = gx, gy
        return
    def move(self,gx,gy):
        self.gx,self.gy = gx,gy
        return
    def draw(self,scr):
        if self.gx >= 0:
            scr.blit(self.pic,\
        (self.x0+ self.gx* PIC_WIDTH, self.y0 + self.gy * PIC_HEIGHT))
        return
class CLS_ground(object):
    def __init__ (self,gpList,x0,y0,gx,gy):
        self.picList = gpList
        self.x0,self.y0 = x0, y0
        self.gx, self.gy = gx, gy
        self.tick = 0
        return
    def draw(self,scr,grid):
        p = 6
        if self.tick <18:
            p = self.tick // 3
        elif self.tick > 317:
            p = self.tick // 3 -100
        self.tick += 1
        scr.blit(self.picList[p],\
        (self.x0 + self.gx * PIC_WIDTH, self.y0 + self.gy * PIC_HEIGHT))
        return p
class CLS_runner(object):
    def __init__(self,runRPL,runLPL,barRPL,barLPL,upPL,\
                 autoPic,holePL,holePR,x0,y0,x,y):
        self.runLPL = RT_init_piclist(runLPL)
        self.runRPL = RT_init_piclist(runRPL)
        self.barLPL = RT_init_piclist(barLPL)
        self.barRPL = RT_init_piclist(barRPL)
        self.upPL = RT_init_piclist(upPL)
        self.autoPic = RT_init_pic(autoPic)
        self.holePL = RT_init_pic(holePL)
        self.holePR = RT_init_pic(holePR)
        self.x0,self.y0,self.x,self.y = x0,y0,x,y
        self.gx,self.gy = 0,0
        self.flag = 4
        self.stat = WAIT_STAT
        self.systick = 0
        self.currentPic = self.autoPic
        return
    def test(self,grid,flag,gx,gy):
        gx += SPEED_X[flag]
        gy += SPEED_Y[flag]
        if gx == GRID_COLS or gx < 0:
            return False
        if gy == GRID_ROWS:
            return False
        return not grid[gy][gx] in (FLOOR_ID, GROUND_ID, VGROUND_ID)
    def get_stat(self,grid,gx,gy):
        stat = grid[gy][gx]
        if stat <= SPACE_ID or stat == HLADDER_ID or stat == VGROUND_ID:
            if gy == GRID_ROWS -1:
                stat = ONGROUND_STAT
            elif grid[gy+1][gx] in (GROUND_ID, FLOOR_ID, POLICE_ID):
                stat = ONGROUND_STAT
            elif grid[gy+1][gx] == LADDER_ID:
                stat = ONLADDER_STAT
            elif (grid[gy+1][gx] <= VGROUND_ID\
                  or grid[gy+1][gx] == BAR_ID\
                  or grid[gy+1][gx] == HLADDER_ID):
                stat = AUTO_STAT
        return stat
    def h_move(self,picList,flag):
        self.x += SPEED_X[flag]*3
        self.y = self.gy * PIC_HEIGHT
        self.currentPic = picList[self.systick // ACT_RENT%len(picList)]
        return
    def v_move(self,picList,flag):
        self.x = self.gx * PIC_WIDTH
        self.y += SPEED_Y[flag]*3
        self.currentPic = picList[self.systick//ACT_RENT%len(picList)]
        return
    def move_auto(self,scr,grid):
        self.v_move([self.autoPic],1)
        return
    def move_bar(self,scr,grid,flag):
        if flag == 0 and self.test(grid,flag,self.gx,self.gy):
            self.h_move(self.barRPL,flag)
        elif flag == 2 and self.test(grid,flag,self.gx,self.gy):
            self.h_move(self.barLPL,flag)
        elif flag == 1 and self.test(grid,flag,self.gx,self.gy):
            self.gx = int(self.x / PIC_WIDTH + 0.5)
            self.stat = AUTO_STAT
            self.move_auto(scr,grid)
        return
    def move_onladder(self,scr,grid,flag):
        if flag == 0 or flag == 2:
            self.move_onground(scr,grid,flag)
        elif flag == 1:
            self.move_ladder(scr,grid,flag)
        return
    
    def move_ladder(self,scr,grid,flag):
        if flag == 0 or flag == 2:
            self.gy = int(self.y/PIC_HEIGHT + 0.5)
            self.move_onground(scr,grid,flag)
            return
        if (self.x+6) % PIC_WIDTH <= 12:
            if flag != 4 and self.test(grid,flag,self.gx,self.gy):
                self.v_move(self.upPL,flag)
        else:
            flag = 2
            if self.gx * PIC_WIDTH < self.x:
                flag = 0
            self.move_onground(scr,grid,flag)
        return
    def move_onground(self,scr,grid,flag):
        pic = self.currentPic
        if flag == 0 and self.test(grid,flag,self.gx,self.gy):
            self.h_move(self.runRPL,flag)
        elif flag == 2 and self.test(grid,flag,self.gx,self.gy):
            self.h_move(self.runLPL,flag)
        return
    def drive(self,scr,grid,flag):
        self.systick += 1
        if flag == pygame.K_z:
            self.currentPic = self.holePL
            self.draw(scr)
            return
        elif flag == pygame.K_x:
            self.currentPic = self.holePR
            self.draw(scr)
            return
        elif flag != 4 and self.stat == WAIT_STAT:
            self.stat = self.get_stat(grid,self.gx,self.gy)
        if self.stat == AUTO_STAT:
            self.move_auto(scr,grid)
        elif self.stat == BAR_ID:
            self.move_bar(scr,grid,flag)
        elif self.stat == LADDER_ID:
            self.move_ladder(scr,grid,flag)
        elif self.stat == ONLADDER_STAT:
            self.move_onladder(scr,grid,flag)
        elif self.stat == ONGROUND_STAT:
            self.move_onground(scr,grid,flag)
        elif self.stat == WAIT_STAT:
            self.h_move(self.runRPL,4)
        self.draw(scr)
        if self.stat == WAIT_STAT:
            return
        gx,gy = self.gx,self.gy
        if (self.x+6) % PIC_WIDTH <= 12:
            gx =(self.x+6) //PIC_WIDTH
        if (self.y+4) % PIC_HEIGHT <= 6:
            gy = (self.y+4) // PIC_HEIGHT
            self.gx,self.gy = gx,gy
            self.stat = self.get_stat(grid,self.gx,self.gy)
        return
    def draw(self,scr):
        scr.blit(self.currentPic,(self.x0+self.x,self.y0+self.y))
        return
    def hole(self,key):
        self.currentPic = self.holePL
        if key == pygame.K_x:
            self.currentPic = self.holePR
        return
class CLS_framework(object):
    def __init__(self,fList,rpList,gpList,ppList,bPic,tPic,nPic,\
               x0,y0,cols,rows):
        self.map = pygame.Surface((PIC_WIDTH * GRID_COLS, PIC_HEIGHT * GRID_ROWS))
        self.picList = RT_init_piclist( fList )
        self.x0,self.y0 = x0,y0
        self.cols, self.rows = cols, rows
        self.grid = []
        self.boxList = []
        self.policeList = []
        self.runner = CLS_runner(rpList[0:3],rpList[3:6],rpList[6:9],
            rpList[9:12],rpList[12:14],rpList[16],rpList[14],rpList[15],
                                x0,y0,14 * PIC_WIDTH, 14 * PIC_HEIGHT)
        self.gpList = []
        for fn in gpList:
            pic = pygame.image.load(fn)
            self.gpList.append(pic)
        self.ppList = ppList
        self.boxPic = RT_init_pic( bPic )
        self.ttlPic = RT_init_pic( tPic )
        print('ttlPic ok')
        self.numPic = pygame.image.load( nPic )
        self.level, self.boxNum, self.holeNum, self.begin = 1,0,0,time.time()
        self.grdList = []
        self.read_level(self.ppList, self.boxPic)
        self.openR, self.openStp = 0,5
        return
    def picno_proc(self,x,y,picNo):
        if picNo<5:
            self.grid[y][x] = picNo + 1
            self.map.blit(self.picList[picNo],(x * PIC_WIDTH, y*PIC_HEIGHT))
        elif picNo == 5:
            self.grid[y][x] = picNo +1
        elif picNo == 6:
            box = CLS_box( self.boxPic, self.x0,self.y0,x,y)
            self.boxList.append(box)
        elif picNo == 7:
            pl = self.ppList
            police = CLS_police(pl[0:3],pl[3:6],pl[6:9],
                                pl[9:12],pl[12:14],pl[14],pl[14],pl[14],
                                self.x0,self.y0,x*PIC_WIDTH,y*PIC_HEIGHT)
            police.x,police.y = x * PIC_WIDTH, y * PIC_HEIGHT
            police.gx, police.gy,police.stat = x,y,WAIT_STAT
            police.plcList = self.policeList
            self.policeList.append(police)
        elif picNo == 8:
            self.runner.x, self.runner.y = x * PIC_WIDTH, y* PIC_HEIGHT
            self.runner.gx, self.runner.gy, self.runner.stat = x,y,WAIT_STAT
        return
    def read_level(self,ppList,bPic):
        fn = open('level' + str(self.level) +'.lrn')
        strList = fn.readlines()
        fn.close()
        self.boxList = []
        self.policeList = []
        self.policeList = []
        self.grdList = []
        self.grid = []
        self.boxNum, self.holeNum = 0,0
        for y in range(self.rows):
            line = [0] * self.cols
            self.grid.append(line)
        self.map.fill((0,0,0))
        for y in range(len(strList)):
            line = strList[y]
            for x in range(len(line)):
                if x  >= self.cols:
                    break
                if not (line[x] in ROLE_LIST):
                    continue
                picNo = ROLE_LIST.index(line[x])
                self.picno_proc(x,y,picNo)
        return
    def can_hole(self,grid,gx,gy,flag):
        dx =1
        if flag == pygame.K_z:
            dx = -1
            if gx == 0:
                return False
        elif gx == GRID_COLS - 1:
            return False
        if(not grid[gy][gx+dx]in (HOLE_ID, SPACE_ID, BAR_ID, HLADDER_ID))\
               or grid[gy+1][gx+dx] != GROUND_ID:
            return False
        self.runner.x,self.runner.y = gx*PIC_WIDTH,gy*PIC_HEIGHT
        grd = CLS_ground(self.gpList, self.x0, self.y0, gx+dx,gy)
        self.grdList.append(grd)
        grid[gy+1][gx+dx] = HOLE_ID
        print('HOLE:', gy+1,gx+dx)
        return True
    def draw(self,scr,flag):
        scr.blit(self.map,(self.x0,self.y0))
        ttlY = self.y0 +GRID_ROWS * PIC_HEIGHT
        scr.blit(self.ttlPic, (self.x0,ttlY))
        if flag > 4:
            if not self.can_hole(self.grid, self.runner.gx, self.runner.gy,flag):
                flag = 4
        if self.openR <= MAX_RADIUS:
            flag,self.runner.stat = 4, WAIT_STAT
        for grd in self.grdList:
            p = grd.draw(scr,self.grid)
            if grd.tick > 330:
                self.grid[grd.gy+1][grd.gx] = GROUND_ID
        for grd in self.grdList:
            if grd.tick > 336:
                self.grdList.pop(self.grdList.index(grd))
        self.runner.drive(scr,self.grid,flag)
        if self.grid[self.runner.gy][self.runner.gx] == GROUND_ID\
        and self.openR > MAX_RADIUS:
            self.openR, self.openStp = MAX_RADIUS,-5
            print('小偷被坑，重新开始游戏。。。')
        if self.runner.stat == WAIT_STAT:
            self.begin = time.time()
        else:
            end = time.time()
            self.write_num(scr,int(end-self.begin),460,ttlY + 7)
        for box in self.boxList:
            box.draw(scr)
            if self.runner.gx == box.gx and self.runner.gy == box.gy:
                self.boxList.pop(self.boxList.index(box))
                self.boxNum += 1
        self.write_num(scr,self.boxNum,30,ttlY+7)
        for police in self.policeList:
            if police.drive(scr,self.grid,self.runner)\
            and self.openR > MAX_RADIUS:
                self.openR, self.openStp = MAX_RADIUS, -5
                print('Catch the thief. Restart the game.')
            holeFlag = 0
            while self.grid[police.gy][police.gx] == GROUND_ID:
                police.y, police.gy, police.gx = -3,0,random.randint(0,27)
                police.x, police.stat = police.gx * PIC_WIDTH,AUTO_STAT
                police.systick, holeFlag = 20,1
            self.holeNum += holeFlag
        self.write_num(scr,self.holeNum,198,ttlY + 7)
        self.write_num(scr,self.level,746,ttlY+7)
        if len(self.boxList) == 0:
            self.show_hladder()
            if self.runner.gy == 0 and self.openStp >0:
                self.level += 1
                self.openR, self.openStp = MAX_RADIUS, -5
        if self.openR <= MAX_RADIUS:
            RT_draw_circle(scr,self.openR)
            self.openR += self.openStp
            if self.openR < 0:
                self.openStp = -self.openStp
                self.read_level(self.ppList, self.boxPic)
        return
    def show_hladder(self):
        for gy in range(len(self.grid)):
            for gx in range(len(self.grid[gy])):
                if self.grid[gy][gx] == HLADDER_ID:
                    self.grid[gy][gx] = LADDER_ID
                    self.map.blit(self.picList[LADDER_ID-1],\
                        (gx*PIC_WIDTH, gy*PIC_HEIGHT))
        return
    def write_num(self,scr,num,x,y):
        x,y = self.x0 + x, self.y0+y
        h = num //100
        scr.blit(self.numPic,(x,y),(h*PIC_WIDTH,0,PIC_WIDTH,PIC_HEIGHT))
        t,x = num // 10 % 1, x + PIC_WIDTH
        scr.blit(self.numPic,(x,y),(t*PIC_WIDTH,0,PIC_WIDTH,PIC_HEIGHT))
        s,x = num % 10, x + PIC_WIDTH
        scr.blit(self.numPic,(x,y),(s*PIC_WIDTH,0,PIC_WIDTH,PIC_HEIGHT))
        return
class CLS_police( CLS_runner):
    def h_move(self,picList,flag):
        self.x += SPEED_X[flag]*1.5
        self.y = self.gy * PIC_HEIGHT
        self.currentPic = picList[self.systick // ACT_RENT % len(picList)]
        return
    def v_move(self,picList,flag):
        self.x = self.gx * PIC_WIDTH
        self.y += SPEED_Y[flag] * 1.5
        self.currentPic = picList[self.systick // ACT_RENT % len(picList)]
        return
    def test( self, grid, flag, gx, gy):
        gx += SPEED_X[flag]
        gy += SPEED_Y[flag]
        if gx == GRID_COLS or gx <0:
            return False
        if gy == GRID_ROWS:
            return False
        for plc in self.plcList:
            if gx == plc.gx and gy == plc.gy:
                return False
        return not grid[gy][gx] in (FLOOR_ID,GROUND_ID,VGROUND_ID)
    def find_updown(self,grid):
        upLD, downLD, downJP = GRID_COLS, GRID_COLS, GRID_COLS
        for dx in range(0,GRID_COLS-self.gx):
            if grid[self.gy][self.gx + dx] == LADDER_ID and upLD > dx:
                upLD = dx
            if self.gy < GRID_ROWS -1:
                if grid[self.gy+1][self.gx+dx] == LADDER_ID and downLD > dx:
                    downLD = dx
                if grid[self.gy+1][self.gx + dx] in [SPACE_ID, VGROUND_ID]:
                    if downJP > dx:
                        downJP = dx
                    if grid[self.gy][self.gx + dx] != BAR_ID:
                        break
            if not self.test( grid, 0, self.gx+dx,self.gy):
                break
        for dx in range(0,-self.gx-1,-1):
            if grid[self.gy][self.gx+dx] == LADDER_ID \
            and abs(upLD) > abs(dx):
                upLD =dx
            if self.gy < GRID_ROWS -1:
                if grid[self.gy+1][self.gx+dx] == LADDER_ID \
                and abs(downLD) > abs(dx):
                    downLD = dx
                if grid[self.gy+1][self.gx+dx]in[SPACE_ID,VGROUND_ID]:
                    if abs(downJP)>abs(dx):
                        downJP = dx
                    if grid[self.gy][self.gx+dx] != BAR_ID:
                        break
            if not self.test(grid,2,self.gx+dx,self.gy):
                break
        return upLD,downLD,downJP
    def drive(self,scr,grid,runner):
        if runner.stat == WAIT_STAT:
            self.draw(scr)
            return False
        flag = self.flag
        upLD,downLD,downJP = self.find_updown(grid)
        if runner.gy > self.gy:
            flag = 1
            down = downLD
            if abs(downLD) > abs(downJP):
                down = downJP
            if down > 0 and down != GRID_COLS:
                flag = 0
            elif down < 0:
                flag = 2
            if flag == 1 \
            and (not self.stat in(AUTO_STAT, ONLADDER_STAT,LADDER_ID,BAR_ID)):
                flag = self.flag
        elif runner.gy < self.gy:
            flag = 3
            if upLD > 0 and upLD != GRID_COLS:
                flag = 0
            elif upLD < 0:
                flag = 2
            elif self.stat != LADDER_ID:
                flag = self.flag
        elif runner.gx > self.gx:
            flag = 0
            if downJP == 1 and grid[self.gy][self.gx+1] != BAR_ID:
                flag = 1
        elif runner.gx < self.gx:
            flag =2
            if downJP == -1 and grid[self.gy][self.gx-1] != BAR_ID:
                flag = 1
        else:
            return True
        self.flag = flag
        if self.stat == HOLE_ID:
            if self.systick > 0:
                grid[self.gy][self.gx] = POLICE_ID
                self.hX,self.hY = self.gx,self.gy
                self.systick = -180
                print('HOLE DOWN:',self.gx,self.gy)
            elif self.systick == 0:
                self.systick = 1
                self.stat = ONGROUND_STAT
                if grid[self.hY][self.hX] == POLICE_ID:
                    grid[self.hY][self.hX] == HOLE_ID
                print('HOLE TO GROUND:',self.gx,self.gy)
                return False
            elif self.systick > -70 and self.systick % 3 == 0:
                self.gx,self.gy = self.hX, self.hY-1
                self.x = self.gx*PIC_WIDTH
                self.v_move(self.upPL,3)
                print('HOLE UP...',self.gx,self.gy)
        self.systick += 1
        if self.stat == WAIT_STAT:
            self.stat = self.get_stat(grid,self.gx,self.gy)
        if self.stat == AUTO_STAT:
            self.move_auto(scr,grid)
        elif self.stat == BAR_ID:
            self.move_bar(scr,grid,flag)
        elif self.stat == LADDER_ID:
            self.move_ladder(scr,grid,flag)
        elif self.stat == ONLADDER_STAT:
            self.move_onladder(scr,grid,flag)
        elif self.stat == ONGROUND_STAT:
            self.move_onground(scr,grid,flag)
        self.draw(scr)
        if self.stat == WAIT_STAT:
            return False
        gx,gy= self.gx,self.gy
        if(self.x+3)%PIC_WIDTH <= 6:
            gx = (self.x+6) // PIC_WIDTH
        if (self.y+3) % PIC_HEIGHT <= 6:
            gy = (self.y+3) // PIC_HEIGHT
        if gx == self.gx and gy == self.gy and self.test!=AUTO_STAT:
            return False
        self.gx,self.gy = round(gx),round(gy)
        if grid[self.gy][self.gx] == HOLE_ID:
            self.stat = HOLE_ID
            return False
        if self.systick > 10:
            self.stat = self.get_stat(grid,self.gx,self.gy)
        return False
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
pygame.display.set_caption('RT LodeRunner v3.0')
clock = pygame.time.Clock()
picList = ['vground.bmp','ground.bmp','floor.bmp','bar.bmp','ladder.bmp']
runList = ['rr01.bmp','rr02.bmp','rr03.bmp','lr01.bmp','lr02.bmp',\
    'lr03.bmp','rbar01.bmp','rbar02.bmp','rbar03.bmp','lbar01.bmp','lbar02.bmp',\
    'lbar03.bmp', 'up01.bmp','up02.bmp','lhole.bmp','rhole.bmp','fall.bmp']
ppList = ['pr01.bmp','pr02.bmp','pr03.bmp','lp01.bmp','lp02.bmp',\
    'lp03.bmp','prbar01.bmp','prbar02.bmp','prbar03.bmp','plbar01.bmp','plbar02.bmp',\
    'plbar03.bmp','pup01.bmp','pup02.bmp','pfall.bmp']
gpList = ['grd00.bmp','grd01.bmp','grd02.bmp','grd03.bmp','grd04.bmp',\
          'grd05.bmp','grd06.bmp','grd07.bmp','grd08.bmp','grd09.bmp',\
          'grd10.bmp','grd11.bmp','grd12.bmp']
fwork = CLS_framework(picList,runList,gpList,ppList,'box.bmp','title.bmp','number.bmp',30,10,28,16)
while True:
    currentFlag = 4
    key_pressed = pygame.key.get_pressed()
    if key_pressed[pygame.K_RIGHT]:
        currentFlag = 0
    elif key_pressed[pygame.K_LEFT]:
        currentFlag = 2
    elif key_pressed[pygame.K_UP]:
        currentFlag = 3
    elif key_pressed[pygame.K_DOWN]:
        currentFlag = 1
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                print('POINT:',fwork.runner.x,fwork.runner.y,\
                      'STAT:',fwork.runner.stat,
    'BLOCK:',(fwork.runner.x+3)//PIC_WIDTH,(fwork.runner.y+3)//PIC_HEIGHT,\
                      'GRID VALUE:', fwork.runner.gx,fwork.runner.gy,fwork.grid[fwork.runner.gy][fwork.runner.gx],\
            'BOX NUM:',len(fwork.boxList))
                print('POLICE',fwork.policeList[0].gx,fwork.policeList[0].gy,\
                      fwork.policeList[0].stat)
            if event.key == pygame.K_z or event.key == pygame.K_x:
                currentFlag = event.key
    fwork.draw(screen,currentFlag)
    pygame.display.update()
    clock.tick(50)
          
                                 



