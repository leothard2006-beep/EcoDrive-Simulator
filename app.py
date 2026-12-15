import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
st.set_page_config(page_title='EcoDrive | Lagrange',layout='wide')
def C(x,y): return 1.2*x*x-.8*x*y+.5*y*y+2.5
st.title('EcoDrive — Simulador automotriz')
st.caption('Modelo académico de optimización mediante multiplicadores de Lagrange')
b=st.sidebar.slider('Demanda energética b',10.,20.,14.,.5)
lo=max(1.5,(b-14)/2); hi=min(6.,(b-4)/2)
xo=float(np.clip(7*b/24,lo,hi)); yo=b-2*xo; co=C(xo,yo)
linked=st.sidebar.checkbox('Mantener restricción',True)
if st.sidebar.button('Optimizar con Lagrange'):
    st.session_state.rpm=xo*1000; st.session_state.speed=yo*10
    st.session_state.opt=True
else: st.session_state.opt=False
low,high=(lo*1000,hi*1000) if linked else (1500.,6000.)
if 'rpm' not in st.session_state: st.session_state.rpm=3000.
st.session_state.rpm=float(np.clip(st.session_state.rpm,low,high))
x=st.sidebar.slider('Motor (RPM)',float(low),float(high),step=1.,key='rpm')/1000
if linked: y=b-2*x
else: y=st.sidebar.slider('Velocidad (km/h)',40.,140.,80.,.1,key='speed')/10
c=C(x,y); feasible=abs(2*x+y-b)<1e-6
cols=st.columns(4)
for col,label,value in zip(cols,['Motor','Velocidad','Consumo horario','Consumo por distancia'],[f'{x*1000:.0f} RPM',f'{y*10:.2f} km/h',f'{c:.2f} L/h',f'{10*c/y:.2f} L/100 km']): col.metric(label,value)
if feasible: st.success(f'Restricción satisfecha. Ahorro potencial: {max(0,100*(c-co)/c):.2f}%')
else: st.warning('Punto fuera de la restricción: no se compara el ahorro.')
a,d=st.columns(2)
for col,val,maximum,title in [(a,x*1000,6000,'Tacómetro (RPM)'),(d,y*10,140,'Velocímetro (km/h)')]:
    col.plotly_chart(go.Figure(go.Indicator(mode='gauge+number',value=val,title={'text':title},gauge={'axis':{'range':[0,maximum]}})).update_layout(height=250,margin=dict(l=30,r=30,t=55,b=10)),use_container_width=True)
X,Y=np.meshgrid(np.linspace(1.5,6,100),np.linspace(4,14,100)); z=C(X,Y); t=np.linspace(lo,hi,200)
a,d=st.columns(2)
f=go.Figure(go.Contour(x=X[0],y=Y[:,0]*10,z=z,colorscale='Viridis',colorbar=dict(title='L/h')))
f.add_scatter(x=t,y=10*(b-2*t),name='Restricción',line=dict(color='white',dash='dash'))
f.add_scatter(x=[xo,x],y=[yo*10,y*10],mode='markers+text',text=['Óptimo','Actual'],textposition='top center',marker=dict(size=12,color=['orange','red']),name='Puntos')
f.update_layout(title='Curvas de nivel',xaxis_title='Motor (kRPM)',yaxis_title='Velocidad (km/h)'); a.plotly_chart(f,use_container_width=True)
f=go.Figure(go.Surface(x=X,y=Y*10,z=z,colorscale='Viridis',showscale=False)); f.add_scatter3d(x=t,y=10*(b-2*t),z=C(t,b-2*t),mode='lines',line=dict(color='red',width=6),name='Restricción'); f.add_scatter3d(x=[xo,x],y=[yo*10,y*10],z=[co,c],mode='markers',marker=dict(size=6,color=['orange','red']),name='Óptimo / actual'); f.update_layout(title='Superficie de consumo 3D',scene=dict(xaxis_title='kRPM',yaxis_title='km/h',zaxis_title='L/h')); d.plotly_chart(f,use_container_width=True)
f=go.Figure(go.Scatter(x=t*1000,y=C(t,b-2*t),name='Consumo condicionado')); f.add_scatter(x=[xo*1000],y=[co],mode='markers',name='Mínimo'); f.update_layout(title='Consumo sobre la restricción',xaxis_title='RPM',yaxis_title='L/h'); st.plotly_chart(f,use_container_width=True)
st.header('Solución matemática')
st.latex(r'C(x,y)=1.2x^2-0.8xy+0.5y^2+2.5')
st.latex(r'2x+y=b,\quad \nabla C=\lambda\nabla g')
st.latex(r'2.4x-0.8y=2\lambda,\quad -0.8x+y=\lambda')
st.latex(r'x=0.7y,\quad x^*=7b/24,\quad y^*=5b/12')
if abs(xo-7*b/24)>1e-8: st.info('El punto estacionario queda fuera del dominio; el mínimo se encuentra en un extremo factible.')
lam=(-.8*xo+yo) if abs(xo-7*b/24)<1e-8 else None
results=pd.DataFrame({'Parámetro':['Demanda b','RPM óptimas','Velocidad óptima (km/h)','Consumo mínimo (L/h)','Lambda interior','Consumo actual (L/h)'],'Valor':[b,xo*1000,yo*10,co,lam,c]}); st.dataframe(results,hide_index=True); st.download_button('Exportar resultados CSV',results.to_csv(index=False),'resultados.csv','text/csv')
st.caption('Modelo académico del informe; no es una simulación física calibrada de un motor real.')
