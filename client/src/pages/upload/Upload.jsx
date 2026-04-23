import React, { useState } from 'react';
import axios from "axios";
import Navbarr from '../../components/navbarr';
import Sidebar from '../../components/sidebar';
import { Card } from '@nextui-org/react';
const Upload = () => {
  const [csv, setCsv] = useState();
  const [status, setStatus] = useState(null);

  const uploadCSV = async (e) => {
    e.preventDefault();
    setStatus(null);

    if (!csv) {
      setStatus({ ok: false, message: "Pick a file first." });
      return;
    }

    // Use relative URL so CRA's proxy handles routing to Flask (avoids CORS issues).
    const url = "/upload";
    const formData = new FormData();
    formData.append("file", csv); 

    try {
      const response = await axios.post(url, formData, {
        headers: {
          "Content-Type": "multipart/form-data", 
        },
      });
      setStatus({ ok: true, message: `Uploaded: ${response.data.filename}` });
    } catch (error) {
      const message =
        error?.response?.data?.error ||
        error?.message ||
        "Upload failed";
      setStatus({ ok: false, message });
    }
  }

  return (
    <>
      <Navbarr/>
      <div className='w-full h-full flex flex-row flex-wrap bg-gradient-to-t from-sky-700 to-blue-500 '>
        <div className='w-1/5 h-full sticky top-0'><Sidebar /></div>
        <div className='w-4/5 h-full flex flex-row flex-wrap justify-center items-center '>
          <Card className='p-10 w-1/2 h-1/2 mt-10'>
          <form className="flex flex-col items-center mt-8" onSubmit={uploadCSV}>
            <label htmlFor="fileInput" className="mb-4 text-lg font-medium">Upload file</label>
            <input
              id="fileInput"
              type="file"
              className="mb-4 border border-gray-300 rounded px-4 py-2"
              onChange={e => setCsv(e.target.files[0])}
            />
            <button
              type="submit"
              className="bg-blue-500 text-white rounded px-4 py-2 hover:bg-blue-600 transition duration-300"
            >
              Upload
            </button>
            {status ? (
              <div className={`mt-4 text-sm ${status.ok ? "text-green-600" : "text-red-600"}`}>
                {status.message}
              </div>
            ) : null}
          </form>
          </Card>
        </div>
      </div>
    </>
  );
}

export default Upload;

