import React from "react";
import { Navbar, NavbarContent, NavbarItem, Link as NextLink, Button } from "@nextui-org/react";
import { Link as RouterLink } from "react-router-dom";

export default function Navbarr(){
  return (
    <Navbar maxWidth="full" className="pt-0 mt-0 " position="sticky">
      <NavbarContent justify="start">
        <Button as={RouterLink} to="/" color="primary">
          ForecastMaster
        </Button>
        </NavbarContent>
      <NavbarContent justify="end">
        <NavbarItem className="hidden lg:flex">
          <NextLink as={RouterLink} to="/login">
            Login
          </NextLink>
        </NavbarItem>
        <NavbarItem>
          <Button as={RouterLink} to="/signup" color="primary" variant="flat">
            Sign Up
          </Button>
        </NavbarItem>
      </NavbarContent>
    </Navbar>
  );
}
