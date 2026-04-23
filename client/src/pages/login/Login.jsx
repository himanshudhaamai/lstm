import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import axios from "axios";

const Login = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState(null);
  const navigate = useNavigate();

  const submitUserLogin = async (e) => {
    e.preventDefault();
    setStatus(null);
    const user = { email, password };

    try {
      // Use relative URL so CRA's proxy forwards it to Flask and avoids CORS issues.
      const url = "/api/account/login";
      const response = await axios.post(url, user, {
        headers: {
          "Content-Type": "application/json",
        },
        withCredentials: true,
      });
      console.log(response.data.message);

      if (response.data.success === true) {
        setStatus({ ok: true, message: response.data.message || "Logged in" });
        setTimeout(() => {
          navigate("/");
        }, 1000);
      } else {
        setStatus({ ok: false, message: response.data.message || "Login failed" });
      }
    } catch (error) {
      const message =
        error?.response?.data?.message ||
        error?.response?.data?.error ||
        error?.message ||
        "Error logging in.";
      setStatus({ ok: false, message });
    }
  };

  return (
    <div className="w-1/3 h-3/4 mx-auto flex flex-col my-20 p-12 border rounded-lg border-gray-400 text-lg">
      <div className="text-4xl font-bold mb-6 text-center">Login</div>
      <form
        id="login"
        className="flex flex-col justify-center h-3/5 gap-12"
        onSubmit={submitUserLogin}
      >
        <div className="flex flex-col gap-2">
          Email
          <input
            className="p-2 text-base border rounded"
            type="text"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </div>
        <div className="flex flex-col gap-2">
          Password
          <input
            className="p-2 text-base border rounded"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />{" "}
          {/* Changed type to 'password' */}
        </div>
      </form>
      <button
        form="login"
        className="bg-blue-500 text-white font-bold py-3 px-20 rounded self-center mt-4 hover:bg-blue-600 transition duration-200"
        type="submit"
      >
        Login
      </button>
      {status ? (
        <div className={`mt-4 text-center text-sm ${status.ok ? "text-green-600" : "text-red-600"}`}>
          {status.message}
        </div>
      ) : null}
      <Link
        className="mt-5 text-center text-blue-500 hover:underline"
        to="/signup"
      >
        Create new account
      </Link>
    </div>
  );
};

export default Login;
