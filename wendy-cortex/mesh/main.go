package main

import (
	"fmt"
	"net"
	"os"
)

func main() {
	fmt.Println("📡 WENDY Go Mesh Node initializing...")
	
	listener, err := net.Listen("tcp", ":1967")
	if err != nil {
		fmt.Printf("⚠️ Mesh port 1967 unavailable: %v\n", err)
		os.Exit(0)
	}
	defer listener.Close()
	
	fmt.Println("✅ Go CRDT Mesh bound to port 1967. Awaiting stigmergy...")
	select {}
}
