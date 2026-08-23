import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  Paper,
  Typography,
  TextField,
  Button,
  Box,
} from "@mui/material";

function VerifyCodeForm() {
  const navigate = useNavigate();

  const [code, setCode] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!code) {
      alert("Please enter the verification code");
      return;
    }

    if (code.length !== 6) {
      alert("Please enter the 6-digit verification code");
      return;
    }

    const email = sessionStorage.getItem("resetEmail");

    if (!email) {
      alert("Email information is missing. Please start again.");
      navigate("/forgot-password");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        "http://127.0.0.1:8000/verify-reset-code",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email: email,
            code: code,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        alert(data.detail || "Invalid verification code.");
        return;
      }

      alert("Verification successful!");

      navigate("/reset-password");

    } catch (error) {
      console.error("Verify Code Error:", error);
      alert("Unable to connect to the server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper
      elevation={3}
      sx={{
        width: 430,
        maxWidth: "100%",
        p: { xs: 3, sm: 4 },
        borderRadius: 3,
        backgroundColor: "#ffffff",
        border: "1px solid #e5edf8",
      }}
    >
      <Typography
        variant="h4"
        align="center"
        sx={{
          color: "#1e3a8a",
          fontWeight: 700,
          mb: 1,
        }}
      >
        Verify Your Email
      </Typography>

      <Typography
        align="center"
        sx={{
          color: "#64748b",
          fontSize: "0.95rem",
          mb: 3,
        }}
      >
        Enter the 6-digit code sent to your email
      </Typography>

      <Box component="form" onSubmit={handleSubmit}>

        <TextField
          fullWidth
          label="Verification Code"
          type="text"
          value={code}
          onChange={(e) => setCode(e.target.value)}
          inputProps={{
            maxLength: 6,
            inputMode: "numeric",
          }}
          required
          sx={{
            mb: 2,
            "& .MuiOutlinedInput-root": {
              borderRadius: 2,
              backgroundColor: "#fbfdff",
            },
          }}
        />

        <Button
          fullWidth
          variant="contained"
          type="submit"
          disabled={loading}
          sx={{
            mt: 1,
            py: 1.4,
            borderRadius: 2,
            backgroundColor: "#2563eb",
            fontWeight: 600,
            fontSize: "1rem",
            textTransform: "none",
            boxShadow: "none",
            "&:hover": {
              backgroundColor: "#1d4ed8",
              boxShadow: "none",
            },
          }}
        >
          {loading ? "Verifying..." : "Verify Code"}
        </Button>

        <Typography
          align="center"
          sx={{
            mt: 3,
            color: "#64748b",
            fontSize: "0.92rem",
          }}
        >
          Didn't receive the code?{" "}

          <button
            type="button"
            onClick={() =>
              alert("Resend will be connected next.")
            }
            style={{
              border: "none",
              background: "none",
              padding: 0,
              cursor: "pointer",
              color: "#2563eb",
              fontWeight: 600,
              fontSize: "0.92rem",
            }}
          >
            Resend Code
          </button>
        </Typography>

        <Typography
          align="center"
          sx={{
            mt: 1.5,
            color: "#64748b",
            fontSize: "0.92rem",
          }}
        >
          <Link
            to="/forgot-password"
            style={{
              textDecoration: "none",
              color: "#1e3a8a",
              fontWeight: 600,
            }}
          >
            Back
          </Link>
        </Typography>

      </Box>
    </Paper>
  );
}

export default VerifyCodeForm;