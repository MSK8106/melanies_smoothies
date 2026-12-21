# Import python packages
import streamlit as st
import os
import requests
from snowflake.snowpark.functions import col

# Write directly to the app
st.title(f":cup_with_straw: Customize Your Smoothie :cup_with_straw:")
st.write(
  """Choose fruits you want in your custom Smoothie!
  """
)

name_on_order = st.text_input("Name on Smoothie:")
st.write("Your name on Smoothie will be:",name_on_order)

cnx=st.connection("snowflake")
#session = get_active_session()
session =  cnx.session()
my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'),col('SEARCH_ON'))
#st.dataframe(data=my_dataframe, use_container_width=True)
#st.stop()

#Convert the snowpark dataframe to Pandas Dataframe so we can use the LOC function
pd_df = my_dataframe.to_pandas()
#st.dataframe(pd_df)
#st.stop()

ingredients_list = st.multiselect(
'Choose upto 5 ingredients:'
,my_dataframe
,max_selections=5
)

if ingredients_list:
    ingredients_string = ''
    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen+' '
        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        st.subheader(fruit_chosen+ ' Nutirtion Information')
        smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/"+fruit_chosen)
        st_df=st.dataframe(data=smoothiefroot_response.json(),use_container_width=True)
    
    my_insert_statement = """INSERT INTO SMOOTHIES.PUBLIC.ORDERS(INGREDIENTS,NAME_ON_ORDER) VALUES('"""+ingredients_string+"""','"""+name_on_order+"""')"""
    #st.write(my_insert_statement)
    #st.stop
    
    time_to_insert = st.button("Submit Order")    
    if time_to_insert:
        session.sql(my_insert_statement).collect()
        
        st.success('Your smoothie is ordered,'+name_on_order,icon="✅")

  

