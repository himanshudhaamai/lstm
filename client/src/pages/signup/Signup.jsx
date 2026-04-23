import React, { useState } from 'react';
import styles from "./signup.module.css";
import axios from 'axios';
import { Link, useNavigate } from 'react-router-dom';

const Signup = () => {
	const [email, setEmail] = useState("");
	const [fname, setFname] = useState("");
	const [lname, setLname] = useState("");
	const [password, setPassword] = useState("");
	const [confirmPassword, setConfirmPassword] = useState("");
	const [status, setStatus] = useState(null);

	const navigate = useNavigate();

	const submitNewUser = async (e) => {
		e.preventDefault();
		setStatus(null);

		if(password !== confirmPassword){
			setStatus({ ok: false, message: "Both passwords should be equal." });
			return;
		}

		const newUser = {
			email, fname, lname, password
		}

		try{
			// Use relative URL so CRA's proxy forwards it to Flask and avoids CORS issues.
			const url = "/api/account/signup";
			const response = await axios.post(url, newUser, {
				headers: {
					"Content-Type" : "application/json"
				},
				withCredentials : true
			});
			console.log(response.data.message);

			if(response.data.success === true) {
				setStatus({ ok: true, message: response.data.message || "Account created" });
				setTimeout(()=> {
					navigate("/");
				},1000);
			} else {
				setStatus({ ok: false, message: response.data.message || "Signup failed" });
			}

		} catch (error) {
			const message =
				error?.response?.data?.message ||
				error?.response?.data?.error ||
				error?.message ||
				"Error creating account.";
			setStatus({ ok: false, message });
		}
	}


	return (
		<div className={styles["signup"]}>
			<div className={styles["heading"]}>Signup</div>
			<form id="signup" className={styles["signup-form"]} onSubmit={submitNewUser}>
				<div className={styles["input-div"]}>	
					Fname 
					<input className={styles["input"]} type='text' value={fname} onChange={e => setFname(e.target.value)}/>
				</div>
				<div className={styles["input-div"]}>	
					Lname 
					<input className={styles["input"]} type='text' value={lname} onChange={e => setLname(e.target.value)}/>
				</div>
				<div className={styles["input-div"]}>	
					Email 
					<input className={styles["input"]} type='text' value={email} onChange={e => setEmail(e.target.value)}/>
				</div>
				<div className={styles["input-div"]}>	
					Password 
					<input className={styles["input"]} type='password' value={password} onChange={e => setPassword(e.target.value)}/>
				</div>
				<div className={styles["input-div"]}>	
					Confirm Password 
					<input className={styles["input"]} type='password' value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)}/>
				</div>
			</form>
			<button form="signup" className={styles["button"]} type='submit'>Submit</button>
			{status ? (
				<div className={`${styles["redirect"]} ${status.ok ? "" : ""}`}>
					<span style={{ color: status.ok ? "#16a34a" : "#dc2626" }}>{status.message}</span>
				</div>
			) : null}
			<Link className={styles["redirect"]} to="/login">Already have an account?</Link>
    </div>
	)
}

export default Signup
