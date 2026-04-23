import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import axios from 'axios';
const FutureSales = (props) => {
  const {showFutureSales} = props;
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

   useEffect(() => {
     if(showFutureSales){
     setError(null);
     // Make an HTTP GET request to the server to fetch the JSON data
     axios.get('/forecast')
       .then(response => {
         if (response?.data && typeof response.data === 'object' && response.data.error) {
           setError(response.data.error);
           setData(null);
           return;
         }
         // Extract the JSON data from the response
         const jsonString = response.data;
         // Parse JSON string into JavaScript object
         let parsedData;
         try {
           parsedData = JSON.parse(jsonString);
         } catch (e) {
           setError("Forecast response was not valid JSON.");
           setData(null);
           return;
         }
         // Extract the sales data from the parsed object
         const salesData = parsedData.Predictions;
         // Convert the sales data object into an array of objects with the desired structure
         const formattedData = Object.entries(salesData).map(([date, sales]) => ({
           Date: new Date(parseInt(date)).toLocaleDateString(),
           Sales: sales
         }));
         // Set the formatted data to state
         setData(formattedData);
       })
       .catch(error => {
         const msg =
           error?.response?.data?.error ||
           error?.message ||
           "Error fetching forecast data.";
         setError(msg);
         setData(null);
       });
       }
   }, [showFutureSales]);
  

  return (
    <ResponsiveContainer width="100%" height="100%">
      {error ? (
        <p style={{ color: "#ff4d4f" }}>{error}</p>
      ) : data ? (
        <LineChart width={600} height={300} data={data}>
          <YAxis dataKey="Sales" />
          <XAxis dataKey="Date" />
          <CartesianGrid strokeDasharray="5 5" />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="Sales" stroke="#FFA500" strokeWidth={2} dot="" />
        </LineChart>
      ) : (
        <p>{showFutureSales ? 'Loading...' : 'Click the Forecast button to view future sales.'}</p>
      )}
    </ResponsiveContainer>
  );
};

export default FutureSales;
