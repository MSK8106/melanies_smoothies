import streamlit as st
from snowflake.snowpark.functions import col, when_matched

st.title(":cup_with_straw: Pending Smoothie Orders :cup_with_straw:")
st.write("Orders that need to be filled")

cnx = st.connection("snowflake")
session = cnx.session()

orders_table = session.table("smoothies.public.orders")
pending_pd = (
    orders_table
    .filter(col("order_filled") == 0)
    .to_pandas()
)

if not pending_pd.empty:
    editable_df = st.data_editor(
        pending_pd,
        disabled=[c for c in pending_pd.columns if c.upper() != "ORDER_FILLED"],
        column_config={
            "ORDER_FILLED": st.column_config.CheckboxColumn("Filled?"),
        },
        hide_index=True,
    )

    if st.button("Submit"):
        # Normalize boolean/int values so ORDER_FILLED stays numeric (0/1) if your table uses NUMBER
        edited_clean = editable_df.copy()
        edited_clean["ORDER_FILLED"] = edited_clean["ORDER_FILLED"].astype(int)

        edited_dataset = session.create_dataframe(edited_clean)

        try:
            orders_table.merge(
                edited_dataset,
                orders_table["ORDER_UID"] == edited_dataset["ORDER_UID"],
                [when_matched().update({"ORDER_FILLED": edited_dataset["ORDER_FILLED"]})],
            )
            st.success("Order(s) Updated!", icon="👍")
            #st.rerun()
        except Exception as err:
            st.error(f"Something went wrong: {err}")
else:
    st.success("There are no pending orders right now.", icon="👍")
