        # Sample CSV Generator (No extra package needed)
        sample_df = pd.DataFrame({
            'Medicine': ['Test Med A', 'Test Med B'],
            'Batch': ['B999', 'B888'],
            'Expiry Date': ['2029-01-01', '2028-12-31'],
            'Qty': [50, 100],
            'Purchase Price': [20.0, 50.0],
            'MRP': [40.0, 100.0],
            'Sales Price': [35.0, 90.0],
            'Type': ['Tablet', 'Capsule']
        })
        csv_data = sample_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Sample Template (CSV)",
            data=csv_data,
            file_name="sample_purchase_upload.csv",
            mime="text/csv"
        )
