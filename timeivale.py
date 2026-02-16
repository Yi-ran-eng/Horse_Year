import time
import random
import matplotlib.pyplot as plt
import numpy as np
import tkinter as tk
from tkinter import messagebox
from functools import partial,wraps
from args_horseyear import argpokl
# ts=time.time()
# t=time.strftime('%Y-%m-%d-%H-%M-%S',time.localtime(ts))
def loop_txt(interval):
    def deco(func):
        class Wrapper:
            def __init__(self,func):
                self.func=func
                wraps(func)(self)
            def __get__(self,instance,onwer):
                #when visit it ,the self is automatically binded on
                if instance is None:
                    return self
                def looped(*args,**kws):
                    self.func(instance,*args,**kws)
                    instance.win.after(interval,lambda :looped(*args,**kws))
                looped.start=lambda *a,**k:looped(*a,**k)
                return looped
        return Wrapper(func)
    return deco

colors=plt.rcParams['axes.prop_cycle'].by_key()['color']
class showcount(tk.Frame):
    def __init__(self,master,text=None,**kw):
        configs=kw.get('config')
        if not isinstance(configs,dict) and configs is not None:
            raise TypeError('config must be dictionary')
        if configs is not None:
            super().__init__(master=master,**configs)
        else:
            super().__init__(master=master)
        self.pack()
        assert text is not None,'parameter blessing must be loaded in'
        self.onshowtxt=[]
        self.createwin(text)
        # self.onshowtxt=[]
    def _examing(self,dotdict,canvas:tk.Canvas):
        for dot in list(dotdict.keys()):
            if dotdict[dot] is not None and -3. <= dotdict[dot] <= 3.:
                #get the position of the dot
                coords=canvas.coords(dot)
                try:
                    x1,y1,x2,y2=coords
                except ValueError:
                    dotdict.pop(dot)
                    continue
                centerx,centery=(x1+x2)/2,(y1+y2)/2
                canvas.delete(dot)
                dotdict.pop(dot)
                explosion=fireworks(getattr(self,'win'),20,(centerx,centery),(5,10),canvas)
                dotlist=explosion.initialfires()
                explosion.moveon(dotlist)
    @loop_txt(interval=2000)
    def _textcontrol(self,cans:tk.Canvas):
        if self.onshowtxt:
            cans.delete(self.onshowtxt[0])
            self.onshowtxt=[]
        if random.random() > 0.5:
            wx=random.randint(int((self.width/2)*0.2),int((self.width/2)*0.8))
            wy=random.randint(int((self.height/2)*0.2),int((self.height/2)*0.8))
        else:
            wx=random.randint(self.width//2+int((self.width/2)*0.2),self.width//2+int((self.width/2)*0.8))
            wy=random.randint(self.height//2+int((self.height/2)*0.2),self.height//2+int((self.height/2)*0.8))
        idx=random.randint(0,1)
        txtshown=cans.create_text(wx,wy,text=getattr(argpokl,f'blessing_{idx}'),
                                  font=('Times New Roman',16),fill='white')
        self.onshowtxt.append(txtshown)
    def examing_loop(self):
        if not self.win.winfo_exists():
            return
        self._examing(self.velocity,self.cans)
        self.win.after(100,self.examing_loop)
    def createwin(self,text):
        '''
        create a toplevel and show text,in this function,self.loopball is called
        remember that win object is binded with self._cancel_all to destroy itself
        '''
        self.velocity={}
        win=tk.Toplevel(master=self)
        self.win=win
        # self.win.after(100,lambda :self._examing())
        win.geometry('1000x1600+10+10')
        win.update()
        win.after_ids=[]
        win.bind('<Destroy>',self._cancel_all)
        frm=tk.Frame(master=win,bg='black',height=2000,width=3200)
        frm.pack(fill='both',expand=True)
        cas=tk.Canvas(master=frm,bg='black',height=2000,width=3200)
        self.cas=cas
        cas.pack(fill='both',expand=True)
        cas.update_idletasks()
        self.width=cas.winfo_width()
        self.height=cas.winfo_height()
        cas.create_text(self.width/2,self.height/2,text=text if text is None else text,
                        font=('Times New Roman',24,'bold'),fill='white')
        self._textcontrol.start(cas)
        self.loopball(cas,win)
        self.win.after(100,self.examing_loop)
    def _cancel_all(self,event=None):
        win=event.widget#get event's all widgets
        if not isinstance(win,tk.Toplevel):
            return
        for aid in getattr(win,'after_ids',[]):
            win.after_cancel(aid)#apply after_cancel function to every widget in win
        win.after_ids.clear()
    def loopball(self,cans:tk.Canvas,WIN:tk.Toplevel):
        '''
        release a group of balls at regular intervals.the way to release balls is calling 
        spawn_oneball func.
        '''
        cans.update_idletasks()#wait untill tk calculates all of the layouts
        self.cans=cans
        visible=True
        if not WIN.winfo_exists():
            return
        self.spawn_oneball(WIN)
        timeit=random.random()
        while timeit < 0.2 or timeit > 0.7:
            timeit=random.random()
        WIN.after(int(timeit*1000),lambda :self.loopball(cans,WIN))#run spawn_oneball at a regular interval

    def spawn_oneball(self,win):
        '''
        produce a series of balls which nearly includes 1 to 3 items at the bottom of canvas ,and balls' color is red
        it is supposed to adjust colors via this function by changing input params.

        for every ball it is allowed to call movestep to complete moving up
        '''
        def toggle(dots:list):
            # self.win.after(100,lambda :self._examing())
            for dot in dots:
                do=dot[0]
                visible=dot[1]#every item in dots has the certain length of 2,the first is the dot object itself
                #，the secend one can be seen as a flag to show whether the ball is visiable,remember that true means CANNOT 
                #see it.
                newstale='hidden' if visible else 'normal'
                self.cans.itemconfigure(do,state=newstale)#a built-in method to control visibility
        widmax,heimax=self.cans.winfo_width(),self.cans.winfo_height()
        cpo=[]
        ballnum=int(random.uniform(2,4))
        for _ in range(ballnum):
            xpo=random.uniform(20,widmax)
            if xpo not in cpo:
                cpo.append(xpo)
        doys=[]
        while cpo:
            xxpo=cpo.pop()
            coloridx=random.randint(0,9)
            cv=self.cans.create_oval(xxpo-10,heimax,xxpo,heimax-10,fill=colors[coloridx],outline='')
            win.after_ids.append(cv)# add every ball into after_ids
            doys.append((cv,True))#the initial visibility is invisible
        # self.velocity={}
        self.win.after(100,lambda :self._examing(self.velocity,self.cas))
        toggle(doys)#use this method to hide balls
        v=v0creation(win.winfo_exists())#a generator to produce initial velocity
        for idx,(di,flag) in enumerate(doys):
            delay=int(random.uniform(100,600))#decide the interval of releasing a ball
            c0=next(v)
            self.velocity[di]=None
            win.after(idx*delay,
                      lambda d=di,f=flag:movestep(self,0,-c0,cv=(d,f),
                                                  contain=self.cans,timespan=10,onwer=win,needupdate=1,doysvelocity=self.velocity))
class fireworks:
    colors=['#FF0000','#0000FF','#008000','#FFFF00','#800080','#FFA500','#FFC0CB','#A52A2A']
    def __init__(self,WIN,firenumber:int,startpositions:tuple,v0span:tuple,tkcanvas:tk.Canvas,**kw):
        '''
        param firenumber: firedots' quantity
        param startpositions:position of the firedots when explosing
        param v0span:the range of firedots' initial velocity

        all of the firedots have a default range of launch angle which is [0,360]
        '''
        assert len(startpositions) == 2,'the length of param startpositions must be 2'
        assert len(v0span) == 2,'length of the range of velocity must be 2'
        self.fire,self.positions=firenumber,startpositions
        self.x0,self.y0=startpositions#position relative to the canvas
        self.vmin,self.vmax=v0span
        self.v0span=v0span
        self.cans=tkcanvas
        self.winn=WIN
        r=kw.get('r')
        if r is not None:
            self.r=r
    def initialfires(self,r=3,
                     colorsx=None):
        '''
        initializing firedots, set the visibility is invisible
        '''
        if hasattr(self,'r'):
            r0=self.r
        else:
            r0=r
        dots=[]
        for _ in range(self.fire):
            color=random.choice(colorsx) if colorsx is not None else random.choice(fireworks.colors)
            b=self.cans.create_oval(self.x0-r0,self.y0-r0,self.x0+r0,self.y0+r0,fill=color,outline='')
            dots.append((b,False))
            self.cans.itemconfigure(b,state='hidden')
        return dots
    def moveon(self,dotlist:list):
        '''
        producing a launch angel that is corresponding to every dot object in dotlist, this angel is
        firedot's reference direction. then we froze the horizontal velocity while keep updating the vertical velocity
        after setting a acceleration in vertical direction
        '''
        for dot,flag in dotlist:
            theta=random.uniform(0,2*np.pi)
            v0=random.uniform(self.vmin,self.vmax)
            vy,vx=v0*np.sin(theta),v0*np.cos(theta)
            self.cans.itemconfigure(dot,state='normal')
            callbacks=partial(movestep,self.winn,vx,-vy,(dot,flag),self.cans,10,self.winn)
            self.winn.after(0,callbacks)
def v0creation(flag):
    '''
    flag is the symbol of alive of win
    '''
    while flag:
        v0=random.randint(15,40)
        yield v0
def movestep(root:tk.Tk,dx,dy,cv:tuple[int,bool],
             contain:tk.Canvas,timespan:float,onwer:tk.Toplevel,needupdate=False,doysvelocity:dict=0):
    tid,flag=cv
    if needupdate:
        if flag:#if flag equals to 0 then the corresponding dot can be seen
            contain.itemconfigure(tid,state='normal')
    st=time.time()
    def rootexam(dy,st,span,root,lastime=None):
        tt=time.time()
        if lastime is None:
            lastime=st
        if tt-st >= span:
            contain.delete(tid)
            if doysvelocity and doysvelocity is not None:
                # print(f'has pop{tid}')
                doysvelocity.pop(tid,None)
        else:
            dy=dy+(tt-lastime)*1
            if doysvelocity:
                doysvelocity[tid]=dy
            contain.move(tid,dx,dy)
            lastime=tt
            aid=root.after(100,lambda :rootexam(dy,st,span,root))
            onwer.after_ids.append(aid)
    rootexam(dy,st,timespan,root)
def counttime(var,root):
    try:
        ts=time.time()
        t=time.strftime('%Y-%m-%d-%H-%M-%S',time.localtime(ts))
        print(t)
        if t == var:
            messagebox.showinfo('2026','大年初一快乐！！！！')
            cs=showcount(master=root,text='happy new year')
        else:   
            root.after(1000,lambda :counttime(var,root))
    except KeyboardInterrupt:
        pass
def suprise(targt,root):
    t=0
    counttime(targt,root)
root=tk.Tk()
root.geometry('2000x3200+10+10')
root.withdraw()
suprise('2026-02-16-20-59-10',root)
try:
    tk.mainloop()
except KeyboardInterrupt:
    pass
