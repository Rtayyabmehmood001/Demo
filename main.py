"""NEXUS Calculator — Android edition. Original calculator logic ported to Kivy."""
import ast, json, math, operator
from pathlib import Path
from kivy.app import App
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle, Line

BG='#0D1117'; PANEL='#151B24'; CARD='#1B2430'; BUTTON='#222D3A'; HOVER='#303D4C'; ACCENT='#53E0C2'; TEXT='#F3F6FB'; MUTED='#8996A8'; RED='#6B263B'
FUNCTIONS={'sqrt':math.sqrt,'sin':lambda x:math.sin(math.radians(x)),'cos':lambda x:math.cos(math.radians(x)),'tan':lambda x:math.tan(math.radians(x)),'asin':lambda x:math.degrees(math.asin(x)),'acos':lambda x:math.degrees(math.acos(x)),'atan':lambda x:math.degrees(math.atan(x)),'log':math.log10,'ln':math.log,'abs':abs,'factorial':math.factorial}
CONSTANTS={'pi':math.pi,'e':math.e}
BINOPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow,ast.Mod:operator.mod}
UNARY={ast.UAdd:operator.pos,ast.USub:operator.neg}

def eval_node(n):
    if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return n.value
    if isinstance(n,ast.Name) and n.id in CONSTANTS: return CONSTANTS[n.id]
    if isinstance(n,ast.BinOp) and type(n.op) in BINOPS:
        a,b=eval_node(n.left),eval_node(n.right)
        if isinstance(n.op,ast.Pow) and abs(b)>100: raise ValueError('Exponent too large')
        r=BINOPS[type(n.op)](a,b)
        if not math.isfinite(r) or abs(r)>1e100: raise ValueError('Result too large')
        return r
    if isinstance(n,ast.UnaryOp) and type(n.op) in UNARY: return UNARY[type(n.op)](eval_node(n.operand))
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
        name=n.func.id
        if name not in FUNCTIONS or len(n.args)!=1 or n.keywords: raise ValueError('Invalid function')
        v=eval_node(n.args[0])
        if name=='factorial':
            if v<0 or v>170 or int(v)!=v: raise ValueError('Factorial requires integer 0–170')
            v=int(v)
        return FUNCTIONS[name](v)
    raise ValueError('Invalid expression')
def safe_calc(s):
    s=s.replace('×','*').replace('÷','/').replace('−','-').replace('^','**')
    return eval_node(ast.parse(s,mode='eval').body)
def fmt(v): return str(int(v)) if isinstance(v,float) and v.is_integer() else f'{v:.12g}'

class RoundButton(Button):
    def __init__(self, text='', bg=BUTTON, fg=TEXT, **kw):
        super().__init__(text=text,background_normal='',background_down='',background_color=(0,0,0,0),color=get_color_from_hex(fg),font_size=sp(17),bold=True,**kw)
        self.fill=bg
        with self.canvas.before:
            self._c=Color(*get_color_from_hex(bg)); self._r=RoundedRectangle(pos=self.pos,size=self.size,radius=[dp(13)])
        self.bind(pos=self._paint,size=self._paint)
    def _paint(self,*_): self._r.pos=self.pos; self._r.size=self.size

class NexusApp(App):
    def build(self):
        self.title='NEXUS Calculator'; self.expr=''; self.history=[]
        self.history_path=Path(self.user_data_dir)/'history.json'; self.history_path.parent.mkdir(parents=True,exist_ok=True)
        try: self.history=json.loads(self.history_path.read_text())[-100:]
        except Exception: self.history=[]
        Window.clearcolor=get_color_from_hex(BG)
        root=BoxLayout(orientation='vertical',padding=[dp(15),dp(12),dp(15),dp(12)],spacing=dp(9))
        header=BoxLayout(size_hint_y=None,height=dp(48),spacing=dp(7))
        mark=Label(text='[b]N[/b]',markup=True,color=get_color_from_hex(ACCENT),font_size=sp(29),size_hint_x=None,width=dp(34))
        name=Label(text='[b]NEXUS[/b]\n[size=10]CALCULATOR / PRO[/size]',markup=True,color=get_color_from_hex(TEXT),halign='left',valign='middle')
        name.bind(size=lambda o,v:setattr(o,'text_size',v))
        hist=RoundButton('History',bg=CARD,fg=ACCENT,size_hint_x=None,width=dp(88),font_size=sp(13)); hist.bind(on_release=lambda *_:self.show_history())
        header.add_widget(mark); header.add_widget(name); header.add_widget(hist); root.add_widget(header)
        self.display=BoxLayout(orientation='vertical',size_hint_y=None,height=dp(125),padding=[dp(16),dp(12)],spacing=dp(5))
        with self.display.canvas.before:
            Color(*get_color_from_hex(PANEL)); self.disp_bg=RoundedRectangle(pos=self.display.pos,size=self.display.size,radius=[dp(20)])
            Color(*get_color_from_hex('#263441')); self.disp_border=Line(rounded_rectangle=(0,0,1,1,dp(20)),width=1)
        self.display.bind(pos=self._display_paint,size=self._display_paint)
        self.expr_label=Label(text='',color=get_color_from_hex(MUTED),font_size=sp(16),halign='right',valign='middle',size_hint_y=.42)
        self.expr_label.bind(size=lambda o,v:setattr(o,'text_size',v))
        self.result_label=Label(text='0',color=get_color_from_hex(ACCENT),font_size=sp(34),bold=True,halign='right',valign='middle',size_hint_y=.58)
        self.result_label.bind(size=lambda o,v:setattr(o,'text_size',v))
        self.display.add_widget(self.expr_label); self.display.add_widget(self.result_label); root.add_widget(self.display)
        science=GridLayout(cols=6,rows=2,spacing=dp(5),size_hint_y=None,height=dp(94))
        for label,val in [('sin','sin('),('cos','cos('),('tan','tan('),('√','sqrt('),('log','log('),('ln','ln('),('π','pi'),('e','e'),('x²','**2'),('xʸ','**'),('1/x','**(-1)'),('n!','factorial(')]:
            b=RoundButton(label,bg='#1B3035',fg=ACCENT,font_size=sp(12)); b.bind(on_release=lambda _,v=val:self.insert(v)); science.add_widget(b)
        root.add_widget(science)
        keys=GridLayout(cols=4,rows=5,spacing=dp(7))
        rows=[['AC','⌫','%','÷'],['7','8','9','×'],['4','5','6','−'],['1','2','3','+'],['HIST','0','.','=']]
        for row in rows:
            for key in row:
                bg,fg=(BUTTON,TEXT)
                if key in ('÷','×','−','+'): bg,fg='#1C3035',ACCENT
                if key=='AC': bg,fg=RED,'#F7D6DF'
                if key=='HIST': bg,fg='#1B3035',ACCENT
                if key=='=': bg,fg=ACCENT,BG
                b=RoundButton(key,bg=bg,fg=fg,font_size=sp(17)); b.bind(on_release=lambda _,k=key:self.press(k)); keys.add_widget(b)
        root.add_widget(keys)
        footer=Label(text='PRECISION  •  SIMPLICITY  •  NEXUS',color=get_color_from_hex(MUTED),font_size=sp(9),size_hint_y=None,height=dp(18))
        root.add_widget(footer)
        Window.bind(on_keyboard=self.keyboard)
        return root
    def _display_paint(self,*_): self.disp_bg.pos=self.display.pos; self.disp_bg.size=self.display.size
    def insert(self,v):
        if self.expr=='Error': self.expr=''
        self.expr+=v; self.update()
    def press(self,k):
        if k=='AC': self.expr=''
        elif k=='⌫': self.expr=self.expr[:-1]
        elif k=='%':
            try:self.expr=fmt(safe_calc(self.expr)/100)
            except Exception:self.expr='Error'
        elif k=='=': self.calculate(); return
        elif k=='HIST': self.show_history(); return
        else:self.insert({'÷':'/','×':'*','−':'-'}.get(k,k)); return
        self.update()
    def calculate(self):
        if not self.expr:return
        old=self.expr
        try:
            result=fmt(safe_calc(old)); self.history.append(f'{old} = {result}'); self.history=self.history[-100:]
            self.history_path.write_text(json.dumps(self.history,indent=2)); self.expr=result
        except Exception:self.expr='Error'
        self.update()
    def update(self):
        self.expr_label.text=self.expr
        if not self.expr:self.result_label.text='0'; return
        if self.expr=='Error':self.result_label.text='Error'; return
        try:self.result_label.text=fmt(safe_calc(self.expr))
        except Exception:self.result_label.text=''
    def show_history(self):
        box=BoxLayout(orientation='vertical',padding=dp(10),spacing=dp(8))
        scroll=ScrollView(); items=GridLayout(cols=1,size_hint_y=None,spacing=dp(4)); items.bind(minimum_height=items.setter('height'))
        if not self.history: items.add_widget(Label(text='No calculations yet',size_hint_y=None,height=dp(45),color=get_color_from_hex(MUTED)))
        for item in reversed(self.history[-60:]):
            b=RoundButton(item,bg=CARD,fg=TEXT,font_size=sp(13),size_hint_y=None,height=dp(48)); b.bind(on_release=lambda _,x=item:self.pick_history(x)); items.add_widget(b)
        scroll.add_widget(items); box.add_widget(scroll)
        controls=BoxLayout(size_hint_y=None,height=dp(44),spacing=dp(8))
        clear=RoundButton('Clear history',bg=RED,fg=TEXT,font_size=sp(13)); clear.bind(on_release=lambda *_:self.clear_history())
        close=RoundButton('Close',bg=BUTTON,fg=TEXT,font_size=sp(13)); close.bind(on_release=lambda *_:self.popup.dismiss())
        controls.add_widget(clear); controls.add_widget(close); box.add_widget(controls)
        self.popup=Popup(title='NEXUS • HISTORY',content=box,size_hint=(.92,.78),background='',background_color=get_color_from_hex(PANEL),title_color=get_color_from_hex(ACCENT),separator_color=get_color_from_hex(ACCENT)); self.popup.open()
    def pick_history(self,item): self.expr=item.split(' = ')[-1]; self.update(); self.popup.dismiss()
    def clear_history(self): self.history=[]; self.history_path.write_text('[]'); self.popup.dismiss(); self.show_history()
    def keyboard(self,window,key,*args):
        if key==13:self.calculate(); return True
        if key==8:self.expr=self.expr[:-1]; self.update(); return True
        if key==27:self.expr=''; self.update(); return True
        return False

if __name__=='__main__': NexusApp().run()
