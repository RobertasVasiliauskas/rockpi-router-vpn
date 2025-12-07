import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
    // 1. Pobierz token z ciasteczek
    const token = request.cookies.get('jwt')?.value

    // 2. Zdefiniuj ścieżki, które chcesz chronić (np. wszystko poza loginem)
    const isLoginPage = request.nextUrl.pathname === '/'

    // 3. Jeśli nie ma tokena i nie jesteśmy na stronie logowania -> Redirect
    if (!token && !isLoginPage) {
        return NextResponse.redirect(new URL('/', request.url))
    }

    return NextResponse.next()
}

// Konfiguracja: Na jakich ścieżkach ma działać middleware
export const config = {
    matcher: [
        /*
         * Dopasuj wszystkie ścieżki z wyjątkiem:
         * - api (trasy API)
         * - _next/static (pliki statyczne)
         * - _next/image (pliki optymalizacji obrazów)
         * - favicon.ico (ikona strony)
         */
        '/((?!api|_next/static|_next/image|favicon.ico).*)',
    ],
}